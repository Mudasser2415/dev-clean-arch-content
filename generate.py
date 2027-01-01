"""
Daily automation for @dev.clean.arch: choose the track and topic for this slot, have an AI write
the carousel, check that every slide fits, and do the bookkeeping.

    python generate.py pick                   # writes json=..., track=..., source=... to GITHUB_OUTPUT
    python generate.py mark <json> <track> <source>
    python generate.py status                 # topics left per track

Which track: tracks.json "schedule" by IST weekday (a list alternates week by week).
Override with env TRACK=<id>. If a track has no topics left, the track with the most
topics left is used instead, so posting never stops while any topic remains.

Which topic in that track:
  1. a hand-written JSON in topics/queue/<track>/ (filename order)
  2. content generated earlier but not posted (topics/generated/<track>/), e.g. after an Instagram outage
  3. the first line of topics/<track>.txt not yet in topics/posted.txt, written by AI

AI provider: ANTHROPIC_API_KEY set -> Claude (paid). Otherwise GitHub Models with GITHUB_TOKEN (free).
LLM_PROVIDER=mock runs an offline test.
"""
import json
import os
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).parent
TOPICS = ROOT / "topics"
CONFIG = json.loads((ROOT / "tracks.json").read_text(encoding="utf-8"))
TRACKS = CONFIG["tracks"]
HANDLE = "@dev.clean.arch"
MAX_ATTEMPTS = 4
MAX_CODE_LINE = 52


def now_ist() -> datetime:
    return datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def live_book(track_id: str) -> dict | None:
    """The e-book this track promotes: the first live one in its 'book' entry, else None."""
    books = CONFIG.get("books", {})
    ids = TRACKS[track_id].get("book") or []
    for bid in [ids] if isinstance(ids, str) else ids:
        b = books.get(bid)
        if b and b.get("live"):
            return b
    return None


def cta_line(track_id: str) -> str:
    b = live_book(track_id)
    if b:
        return f"Comment {b['keyword']} and I'll DM you free chapters of the {b['title']}."
    return "Turn on post notifications so you don't miss tomorrow's topic."


def branding(track_id: str) -> dict:
    tr = TRACKS[track_id]
    b = live_book(track_id)
    second = (f"Comment {b['keyword']} for free chapters of the {b['title']}" if b
              else "Turn on notifications for tomorrow's topic")
    return {
        "handle": HANDLE,
        "series": f"{tr['name']} Daily",
        "cta": {"title": f"Save this for your next {tr['interview']} interview",
                "lines": ["Follow for daily .NET, React, Python, SQL and AI topics", second]},
    }


COMMENT_LINE = re.compile(r"^\s*(?:\W\s*)?(?:comment|turn on post notifications)\b.*$", re.I | re.M)


def apply_cta(t: dict, track_id: str) -> dict:
    """Set the CTA slide and the caption's comment line for this track. Works for AI and hand-written posts."""
    t.update(branding(track_id))
    cap = COMMENT_LINE.sub("", t.get("caption", "")).strip()
    cap = re.sub(r"\n{3,}", "\n\n", cap)
    paras = cap.split("\n\n")
    tag_i = next((i for i, p in enumerate(paras) if p.lstrip().startswith("#")), len(paras))
    paras.insert(tag_i, cta_line(track_id))
    t["caption"] = "\n\n".join(paras)
    return t


def rules(track_id: str) -> str:
    tr = TRACKS[track_id]
    return f"""You write Instagram carousel content for {HANDLE}, a developer channel. This post is in the "{tr['name']}" series,
for developers learning the topic and preparing for interviews.
Return ONLY one JSON object with exactly the same keys and structure as the example. No markdown fences, no commentary.
The example is about a C# topic: copy its STRUCTURE and length, not its language or content.

Code language:
- {tr['language_rules']}
- Set "code_lang" to exactly one of: {", ".join(tr['code_langs'])} (the language used in all three code fields).
- example.file: a realistic file name for that language.

Length rules (they keep every slide readable on a 1080x1350 image):
- definition.title: a natural question heading, max 8 words.
- definition.text: max 45 words. definition.points: exactly 4 items, max 9 words each.
- example.analogy_title: max 4 words. example.analogy: max 40 words, an everyday analogy.
- example.caption: starts with "In production:", max 12 words.
- example.code: max 8 lines. bad_good.bad and bad_good.good: max 6 lines each, same scenario in both,
  with one short comment line explaining the problem or the fix. Every code line max 52 characters.
- bad_good.why: max 30 words.
- interview.question: a real interview question, max 14 words.
- interview.answer: exactly 3 items, max 22 words each. interview.fix: max 18 words.
- interview.followup: starts with "Follow-up:", max 22 words.
- cover.title: max 4 words. cover.kicker: 1-3 words in CAPITALS.
- caption: 2-3 short paragraphs, then "Save this for your next {tr['interview']} interview and follow {HANDLE} for a new topic every day.",
  then 6-10 hashtags (do not add any "Comment ..." line; it is added automatically) such as: {tr['hashtags']}.
  Max 1,500 characters.
- Wrap code identifiers that appear in prose in `backticks`.

Accuracy rules (most important):
- All code must be valid and technically correct. Use only real, existing APIs and syntax.
- If unsure that an API exists, use a simpler approach you are sure of.
- Interview answers must be factually correct. No marketing language, no exaggeration.
"""


# ---------------------------------------------------------------- AI providers
def http_json(url: str, body: dict, headers: dict) -> dict:
    """POST JSON and return the parsed reply. Retries rate limits, server errors and
    empty or non-JSON replies (GitHub Models sometimes answers 200 with an empty body)."""
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **headers})
    last = ""
    for attempt in range(5):
        wait = 20 * (attempt + 1)
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                raw = r.read().decode("utf-8", errors="replace")
                try:
                    return json.loads(raw)
                except json.JSONDecodeError:
                    last = f"HTTP {r.status}, non-JSON reply: {raw[:300]!r}"
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:500]
            last = f"HTTP {e.code}: {msg}"
            if e.code not in (408, 429, 500, 502, 503, 504, 529):
                sys.exit(f"AI provider error {last}")
            retry_after = e.headers.get("retry-after") if e.headers else None
            if retry_after and retry_after.isdigit():
                wait = min(int(retry_after) + 1, 300)
        except (urllib.error.URLError, TimeoutError) as e:
            last = f"network error: {e}"
        print(f"  AI call attempt {attempt + 1} failed ({last}); retrying in {wait}s", file=sys.stderr)
        time.sleep(wait)
    raise RuntimeError(f"AI provider kept failing: {last}")


GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/openai"


def gemini_models(key: str) -> list[str]:
    """Models to try, best first. GEMINI_MODEL wins; otherwise pick the newest stable Flash models."""
    if os.environ.get("GEMINI_MODEL"):
        return [os.environ["GEMINI_MODEL"]]
    names = []
    try:
        req = urllib.request.Request(f"{GEMINI_BASE}/models", headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            names = [m["id"].split("/")[-1] for m in json.loads(r.read()).get("data", [])]
    except Exception as e:  # listing is a convenience; fall back to known names
        print(f"  could not list Gemini models ({e})", file=sys.stderr)
    skip = ("image", "tts", "audio", "live", "embedding", "vision", "exp", "learnlm", "thinking")

    def version(n: str) -> tuple:
        m = re.search(r"gemini-(\d+)(?:\.(\d+))?", n)
        return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)

    flash = [n for n in names if n.startswith("gemini-") and "flash" in n and not any(k in n for k in skip)]
    # stable before preview, full Flash before Flash-Lite, newest version first
    flash.sort(key=lambda n: ("preview" in n, "lite" in n, tuple(-x for x in version(n))))
    return (flash[:3] or []) + [m for m in ("gemini-flash-latest", "gemini-2.5-flash") if m not in flash[:3]]


def ask_ai(messages: list[dict]) -> str:
    provider = os.environ.get("LLM_PROVIDER") or (
        "gemini" if os.environ.get("GEMINI_API_KEY") else
        "anthropic" if os.environ.get("ANTHROPIC_API_KEY") else "")
    if provider == "mock":
        return mock_reply(messages)
    if provider == "anthropic":
        res = http_json("https://api.anthropic.com/v1/messages",
                        {"model": os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5"), "max_tokens": 4000,
                         "system": messages[0]["content"], "messages": messages[1:]},
                        {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"})
        return "".join(b.get("text", "") for b in res["content"])
    if provider != "gemini":
        sys.exit("No AI provider configured. Add a GEMINI_API_KEY secret (free, from aistudio.google.com) "
                 "and pass it to this step. Note: GitHub Models was retired by GitHub on 30 July 2026.")
    key = os.environ["GEMINI_API_KEY"]
    models = gemini_models(key)
    for i, model in enumerate(models):
        body = {"model": model, "messages": messages, "temperature": 0.4,
                "response_format": {"type": "json_object"}}
        try:
            try:
                res = http_json(f"{GEMINI_BASE}/chat/completions", body, {"Authorization": f"Bearer {key}"})
            except SystemExit as e:  # 400 for an option this model doesn't take: retry once without JSON mode
                if "400" not in str(e):
                    raise
                body.pop("response_format")
                res = http_json(f"{GEMINI_BASE}/chat/completions", body, {"Authorization": f"Bearer {key}"})
            return res["choices"][0]["message"]["content"]
        except (RuntimeError, KeyError, IndexError, TypeError, SystemExit) as e:
            if i == len(models) - 1:
                sys.exit(f"All Gemini models failed. Last error: {e}")
            print(f"  {model} failed ({e}); trying {models[i + 1]}", file=sys.stderr)


def mock_reply(messages: list[dict]) -> str:
    """Offline test: the first reply overflows on purpose; the retry returns content that fits."""
    ex = json.loads((TOPICS / "example.json").read_text(encoding="utf-8"))
    ex["topic"] = re.search(r"Topic: (.+)", messages[1]["content"]).group(1).strip()
    ex["code_lang"] = re.search(r"exactly one of: ([a-z]+)", messages[0]["content"]).group(1)
    if len(messages) == 2:
        ex["definition"]["text"] = " ".join(["This sentence is far too long for the slide."] * 40)
    return json.dumps(ex)


# ---------------------------------------------------------------- validation
def parse(reply: str) -> dict:
    m = re.search(r"\{.*\}", reply.strip(), re.S)
    if not m:
        raise ValueError("reply contained no JSON object")
    return json.loads(m.group(0))


def check(t: dict, example: dict, track_id: str) -> list[str]:
    errs = []

    def same_shape(a, b, path=""):
        if isinstance(b, dict):
            if not isinstance(a, dict):
                errs.append(f"{path or 'root'} must be an object")
                return
            for k in b:
                if k not in a:
                    errs.append(f"missing key {path}{k}")
                else:
                    same_shape(a[k], b[k], f"{path}{k}.")
        elif isinstance(b, list) and not isinstance(a, list):
            errs.append(f"{path[:-1]} must be a list")
        elif isinstance(b, str) and not (isinstance(a, str) and a.strip()):
            errs.append(f"{path[:-1]} must be a non-empty string")

    same_shape(t, example)
    if errs:
        return errs
    if t.get("code_lang") not in TRACKS[track_id]["code_langs"]:
        errs.append(f"code_lang must be one of {TRACKS[track_id]['code_langs']}")
    if len(t["definition"]["points"]) != 4:
        errs.append("definition.points must have exactly 4 items")
    if len(t["interview"]["answer"]) != 3:
        errs.append("interview.answer must have exactly 3 items")
    for key, code, max_lines in (("example.code", t["example"]["code"], 8),
                                 ("bad_good.bad", t["bad_good"]["bad"], 6),
                                 ("bad_good.good", t["bad_good"]["good"], 6)):
        lines = code.split("\n")
        if len(lines) > max_lines:
            errs.append(f"{key} has {len(lines)} lines; max is {max_lines}")
        for ln in lines:
            if len(ln) > MAX_CODE_LINE:
                errs.append(f"{key} line too long ({len(ln)} chars, max {MAX_CODE_LINE}): {ln.strip()[:40]}...")
    if len(t["caption"]) > 2200:
        errs.append("caption is longer than 2,200 characters")
    if HANDLE not in t["caption"]:
        errs.append(f"caption must mention {HANDLE}")
    return errs


def generate(topic: str, track_id: str) -> dict:
    import render  # local module

    example = json.loads((TOPICS / "example.json").read_text(encoding="utf-8"))
    example["code_lang"] = "csharp"
    messages = [
        {"role": "system", "content": rules(track_id) + "\nExample (structure only):\n" + json.dumps(example, ensure_ascii=False, indent=1)},
        {"role": "user", "content": f"Topic: {topic}\nWrite the carousel JSON for this topic."},
    ]
    base = messages[:]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        reply = ask_ai(messages)
        try:
            t = parse(reply)
            apply_cta(t, track_id)  # branding and the comment line are fixed; the AI can't change them
            t.setdefault("cover", {})["highlight"] = example["cover"]["highlight"]
            t["cover"]["subtitle"] = example["cover"]["subtitle"]
            t["track"] = track_id
            problems = check(t, example, track_id)
            if not problems:
                with tempfile.TemporaryDirectory() as tmp:
                    _, problems = render.render_topic(t, tmp)
        except (ValueError, json.JSONDecodeError, KeyError, TypeError, AttributeError) as e:
            problems = [f"invalid JSON: {e}"]
        if not problems:
            print(f"Generated '{topic}' ({track_id}) on attempt {attempt}")
            return t
        print(f"Attempt {attempt} rejected: {problems}")
        # resend only the last attempt so requests stay within free-tier size limits
        messages = base + [{"role": "assistant", "content": reply},
                           {"role": "user", "content": "Fix these problems and return the full corrected JSON only. "
                                                       "If a slide is too tall, make its text shorter:\n- " + "\n- ".join(problems)}]
    sys.exit(f"Could not produce a valid carousel for '{topic}' after {MAX_ATTEMPTS} attempts. Nothing posted this slot.")


# ---------------------------------------------------------------- topic selection
def topic_lines(track_id: str) -> list[str]:
    f = TOPICS / f"{track_id}.txt"
    if not f.exists():
        return []
    return [ln.strip() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]


def posted(track_id: str) -> set[str]:
    f = TOPICS / "posted.txt"
    if not f.exists():
        return set()
    out = set()
    for ln in f.read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in ln.split("|")]
        if len(parts) == 3 and parts[1] == track_id:
            out.add(parts[2].lower())
    return out


def ready_items(track_id: str) -> list[Path]:
    items = []
    for d in (TOPICS / "queue" / track_id, TOPICS / "generated" / track_id):
        if d.exists():
            items += sorted(d.glob("*.json"))
    return items


def remaining(track_id: str) -> int:
    done = posted(track_id)
    return len(ready_items(track_id)) + len([t for t in topic_lines(track_id) if t.lower() not in done])


def scheduled_track() -> str:
    if os.environ.get("TRACK"):
        return os.environ["TRACK"]
    now = now_ist()
    one_off = CONFIG.get("overrides", {}).get(now.strftime("%Y-%m-%d"))  # a single date's track
    if one_off:
        return one_off
    plan = CONFIG["schedule"][now.strftime("%a").lower()]
    if isinstance(plan, dict):  # optional morning/evening plan: {"am": ..., "pm": ...}
        plan = plan[os.environ.get("SLOT") or ("am" if now.hour < 14 else "pm")]
    if isinstance(plan, list):  # alternate week by week
        plan = plan[now.isocalendar().week % len(plan)]
    return plan


def output(**kv) -> None:
    for k, v in kv.items():
        print(f"{k.upper()}={v}")
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a", encoding="utf-8") as f:
            for k, v in kv.items():
                f.write(f"{k}={v}\n")


def pick() -> None:
    track_id = scheduled_track()
    if track_id not in TRACKS:
        sys.exit(f"Unknown track '{track_id}'. Use one of: {', '.join(TRACKS)}")
    if remaining(track_id) == 0:
        fallback = max(TRACKS, key=remaining)
        if remaining(fallback) == 0:
            print("::warning::Every topic list is used up. Add topics to topics/<track>.txt.")
            output(json="", track="", source="")
            return
        print(f"::notice::Track '{track_id}' has no topics left; using '{fallback}' instead.")
        track_id = fallback

    ready = ready_items(track_id)
    if ready:
        source = "queue" if "queue" in ready[0].parts else "list"
        item = json.loads(ready[0].read_text(encoding="utf-8"))
        ready[0].write_text(json.dumps(apply_cta(item, track_id), indent=2, ensure_ascii=False), encoding="utf-8")
        output(json=ready[0].as_posix(), track=track_id, source=source)
        return

    done = posted(track_id)
    topic = next(t for t in topic_lines(track_id) if t.lower() not in done)
    t = generate(topic, track_id)
    gen = TOPICS / "generated" / track_id
    gen.mkdir(parents=True, exist_ok=True)
    path = gen / f"{now_ist():%Y-%m-%d-%H%M}-{slug(topic)}.json"
    t["source_line"] = topic
    path.write_text(json.dumps(t, indent=2, ensure_ascii=False), encoding="utf-8")
    output(json=path.as_posix(), track=track_id, source="list")


def mark(json_path: str, track_id: str, source: str) -> None:
    p = Path(json_path)
    done = TOPICS / "done" / track_id
    done.mkdir(parents=True, exist_ok=True)
    data = json.loads(p.read_text(encoding="utf-8"))
    shutil.move(str(p), done / p.name)
    line = data.get("source_line") or data["topic"]
    with open(TOPICS / "posted.txt", "a", encoding="utf-8") as f:
        f.write(f"{now_ist():%Y-%m-%d %H:%M} | {track_id} | {line}\n")
    # the evening Reel job turns this topic into a Reel
    (TOPICS / "latest.txt").write_text((done / p.name).relative_to(ROOT).as_posix() + "\n", encoding="utf-8")


def status() -> None:
    for tid, tr in TRACKS.items():
        print(f"{tid:14} {tr['name']:20} {remaining(tid):3} topics left")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pick":
        pick()
    elif cmd == "mark" and len(sys.argv) == 5:
        mark(*sys.argv[2:5])
    elif cmd == "status":
        status()
    else:
        sys.exit(__doc__)
