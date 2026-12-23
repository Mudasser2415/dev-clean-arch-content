"""
Carousel renderer: one topic JSON -> 6 Instagram slides (1080x1350 PNG) + a PDF for LinkedIn.

Slides: cover, 1 Definition, 2 Real-world example, 3 Bad vs good code, 4 Interview question, CTA.
Open-source stack: Python, Pygments (syntax highlighting), Playwright/Chromium (HTML -> PNG), Pillow (PDF).

Usage:
    pip install playwright pygments pillow
    python -m playwright install chromium
    python render.py topics/async-await.json            # writes to out/<topic-slug>/
    python render.py topics/async-await.json --html     # also keeps the HTML for tweaking
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

from reflow import reflow
from vscode_style import highlight as vs_highlight

ROOT = Path(__file__).parent
W, H = 1080, 1350

# ---- brand: change these once and every carousel follows ---------------------------
BRAND = {
    "bg": "#0B1020",
    "ink": "#F4F6FB",
    "muted": "#9AA4BF",
    "accent": "#8B6CFF",      # .NET-style purple
    "accent2": "#3FD0C9",     # cyan
    "bad": "#FF5F6D",
    "good": "#3DDC84",
    "backdrop": "#ABB8C3",    # Carbon grey-blue
    "window": "#1E1E1E",      # VS Code dark
    "code_style": "one-dark",
    "lang": "csharp",
}


def inline(text: str) -> str:
    """Escape text and turn `backticks` into inline code chips."""
    out = html.escape(text)
    return re.sub(r"`([^`]+)`", r'<code class="ic">\1</code>', out)


CURRENT_LANG = [BRAND["lang"]]  # set per topic from its "code_lang" field


EXT = {"csharp": ".cs", "javascript": ".js", "jsx": ".jsx", "typescript": ".ts", "tsx": ".tsx",
       "python": ".py", "tsql": ".sql", "yaml": ".yaml", "json": ".json", "docker": "",
       "bash": ".sh", "terraform": ".tf", "hcl": ".tf"}


def fname(base: str) -> str:
    lang = CURRENT_LANG[0]
    if lang == "docker":
        return f"{base}.Dockerfile"
    ext = EXT.get(lang, ".txt")
    return f"{base.lower()}{ext}" if lang in ("python", "tsql", "bash", "terraform", "hcl", "yaml") else f"{base}{ext}"


def code_window(code: str, title: str = "Program.cs", size: int = 26) -> str:
    # VS Code Dark+ colours (same as the e-books); join lines that fit in 52 characters
    body = vs_highlight(reflow(code, limit=52), CURRENT_LANG[0])
    return f"""
    <div class="backdrop"><div class="window">
      <div class="bar"><i style="background:#FF5F56"></i><i style="background:#FFBD2E"></i>
        <i style="background:#27C93F"></i><span>{html.escape(title)}</span></div>
      <pre style="font-size:{size}px">{body}</pre>
    </div></div>"""


def css() -> str:
    b = BRAND
    pyg = ""
    fonts = (ROOT / "fonts").resolve().as_uri()
    return f"""
    @font-face {{ font-family: JBM; src: url('{fonts}/jetbrains-mono-latin-400-normal.woff2'); font-weight:400; }}
    @font-face {{ font-family: JBM; src: url('{fonts}/jetbrains-mono-latin-700-normal.woff2'); font-weight:700; }}
    @font-face {{ font-family: Inter; src: url('{fonts}/inter-latin-400-normal.woff2'); font-weight:400; }}
    @font-face {{ font-family: Inter; src: url('{fonts}/inter-latin-600-normal.woff2'); font-weight:600; }}
    @font-face {{ font-family: Inter; src: url('{fonts}/inter-latin-700-normal.woff2'); font-weight:700; }}
    @font-face {{ font-family: Inter; src: url('{fonts}/inter-latin-800-normal.woff2'); font-weight:800; }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width:{W}px; height:{H}px; }}
    body {{ font-family: Inter, 'DejaVu Sans', sans-serif; color:{b['ink']}; background:{b['bg']};
           background-image: radial-gradient(900px 600px at 105% -10%, {b['accent']}40, transparent 60%),
                             radial-gradient(800px 600px at -10% 110%, {b['accent2']}26, transparent 60%); }}
    .slide {{ width:{W}px; height:{H}px; padding:72px 80px 64px; display:flex; flex-direction:column; }}
    header {{ display:flex; justify-content:space-between; align-items:center; font-size:24px; color:{b['muted']}; }}
    .brand {{ display:flex; align-items:center; gap:12px; font-weight:600; color:{b['ink']}; }}
    .brand i {{ width:14px; height:14px; border-radius:50%; background:{b['accent2']}; box-shadow:0 0 18px {b['accent2']}; }}
    main {{ flex:1; display:flex; flex-direction:column; justify-content:center; gap:34px; overflow:hidden; }}
    .label {{ font-size:24px; letter-spacing:4px; font-weight:700; color:{b['accent2']}; text-transform:uppercase; }}
    h1 {{ font-size:68px; line-height:1.08; font-weight:800; letter-spacing:-1.5px; }}
    h2 {{ font-size:54px; line-height:1.12; font-weight:800; letter-spacing:-1px; }}
    p, li {{ font-size:32px; line-height:1.5; color:#DCE1EE; }}
    .muted {{ color:{b['muted']}; }}
    ul {{ list-style:none; display:flex; flex-direction:column; gap:16px; }}
    li {{ padding-left:44px; position:relative; }}
    li::before {{ content:''; position:absolute; left:4px; top:17px; width:16px; height:16px; border-radius:4px;
                 background:linear-gradient(135deg,{b['accent']},{b['accent2']}); }}
    .card {{ background:#FFFFFF0D; border:1px solid #FFFFFF1F; border-radius:24px; padding:32px 36px; }}
    .ic {{ font-family:JBM, monospace; font-size:0.88em; background:{b['accent']}33; color:#D9CFFF;
           padding:2px 10px; border-radius:8px; }}
    .backdrop {{ background:{b['backdrop']}; padding:26px; border-radius:20px; }}
    .window {{ background:{b['window']}; border-radius:12px; box-shadow:0 20px 50px #0008; overflow:hidden; }}
    .bar {{ display:flex; align-items:center; gap:10px; padding:16px 20px 4px; }}
    .bar i {{ width:16px; height:16px; border-radius:50%; display:inline-block; }}
    .bar span {{ margin-left:auto; margin-right:auto; transform:translateX(-30px); font-family:JBM; font-size:18px; color:#8A8F98; }}
    pre {{ font-family:JBM, monospace; color:#D4D4D4; line-height:1.58; padding:14px 28px 26px; white-space:pre; background:transparent !important; }}
    {pyg}
    pre {{ background:transparent !important; }}
    pre, pre *, .ic {{ font-variant-ligatures:none !important; font-feature-settings:"liga" 0, "calt" 0, "dlig" 0 !important; }}
    .tag {{ display:inline-flex; align-items:center; gap:10px; font-size:26px; font-weight:800; letter-spacing:2px;
            padding:8px 18px; border-radius:999px; margin-bottom:14px; }}
    .tag.bad {{ background:{b['bad']}26; color:{b['bad']}; }}
    .tag.good {{ background:{b['good']}26; color:{b['good']}; }}
    .q {{ font-size:46px; font-weight:800; line-height:1.18; }}
    .qmark {{ font-size:28px; font-weight:800; color:{b['bg']}; background:{b['accent2']}; border-radius:12px; padding:6px 16px; display:inline-block; }}
    ol {{ counter-reset:s; list-style:none; display:flex; flex-direction:column; gap:14px; }}
    ol li {{ counter-increment:s; padding-left:58px; font-size:30px; }}
    ol li::before {{ content:counter(s); background:none; border:2px solid {b['accent']}; color:#D9CFFF; width:38px; height:38px;
                    border-radius:50%; top:4px; left:0; font-size:20px; font-weight:800; display:flex; align-items:center; justify-content:center; }}
    .fix {{ border-left:6px solid {b['good']}; }}
    footer {{ display:flex; align-items:center; justify-content:space-between; font-size:24px; color:{b['muted']}; gap:24px; }}
    .progress {{ flex:1; height:6px; background:#FFFFFF1A; border-radius:6px; overflow:hidden; }}
    .progress b {{ display:block; height:100%; background:linear-gradient(90deg,{b['accent']},{b['accent2']}); }}
    .grad {{ background:linear-gradient(90deg,{b['accent']},{b['accent2']}); -webkit-background-clip:text; color:transparent; }}
    """


def frame(t: dict, idx: int, total: int, inner: str, label: str = "") -> str:
    swipe = "Swipe →" if idx < total else "Save ↓"
    lab = f'<div class="label">{label}</div>' if label else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css()}</style></head>
    <body><div class="slide">
      <header><div class="brand"><i></i>{html.escape(t['series'])}</div><div>{idx:02d} / {total:02d}</div></header>
      <main>{lab}{inner}</main>
      <footer><span>{html.escape(t['handle'])}</span><div class="progress"><b style="width:{idx / total * 100:.0f}%"></b></div><span>{swipe}</span></footer>
    </div></body></html>"""


def build_slides(t: dict) -> list[tuple[str, str]]:
    CURRENT_LANG[0] = t.get("code_lang", BRAND["lang"])
    c, d, e, bg, iq, cta = t["cover"], t["definition"], t["example"], t["bad_good"], t["interview"], t["cta"]
    total = 6
    s = []
    s.append(("00-cover", frame(t, 1, total, f"""
        <div class="label">{inline(c['kicker'])}</div>
        <h1 style="font-size:104px">{inline(c['title'])}</h1>
        <h2 class="grad">{inline(c['highlight'])}</h2>
        <p class="muted" style="font-size:34px">{inline(c['subtitle'])}</p>""")))
    pts = "".join(f"<li>{inline(p)}</li>" for p in d["points"])
    s.append(("01-definition", frame(t, 2, total, f"""
        <h2>{inline(d.get('title') or 'What is ' + t['topic'] + '?')}</h2>
        <p>{inline(d['text'])}</p>
        <div class="card"><ul>{pts}</ul></div>""", "01 — Definition")))
    s.append(("02-real-world", frame(t, 3, total, f"""
        <h2>{inline(e['analogy_title'])}</h2>
        <p>{inline(e['analogy'])}</p>
        <p class="muted" style="font-size:26px">{inline(e['caption'])}</p>
        {code_window(e['code'], e.get('file', 'Program.cs'), 27)}""", "02 — Real-world example")))
    s.append(("03-bad-vs-good", frame(t, 4, total, f"""
        <div><span class="tag bad">✕ BAD</span>{code_window(bg['bad'], fname('Bad'), 26)}</div>
        <div><span class="tag good">✓ GOOD</span>{code_window(bg['good'], fname('Good'), 26)}</div>
        <p style="font-size:28px">{inline(bg['why'])}</p>""", "03 — Bad vs good code")))
    steps = "".join(f"<li>{inline(a)}</li>" for a in iq["answer"])
    s.append(("04-interview", frame(t, 5, total, f"""
        <div><span class="qmark">Q</span></div>
        <div class="q">{inline(iq['question'])}</div>
        <ol>{steps}</ol>
        <div class="card fix"><p style="font-size:30px"><b>Fix:</b> {inline(iq['fix'])}</p></div>
        <p class="muted" style="font-size:26px">{inline(iq['followup'])}</p>""", "04 — Interview question")))
    lines = "".join(f"<li>{inline(x)}</li>" for x in cta["lines"])
    s.append(("05-cta", frame(t, 6, total, f"""
        <h1>{inline(cta['title'])}</h1>
        <div class="card"><ul>{lines}</ul></div>
        <p class="grad" style="font-size:40px;font-weight:800">{html.escape(t['handle'])}</p>""")))
    return s


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


SLIDE_FIELD = {"00-cover": "cover", "01-definition": "definition", "02-real-world": "example",
               "03-bad-vs-good": "bad_good", "04-interview": "interview", "05-cta": "cta"}


def render_topic(t: dict, out_root, keep_html: bool = False):
    """Render one topic. Returns (output folder, list of problems). A problem = text that doesn't fit."""
    out = Path(out_root) / slug(t["topic"])
    out.mkdir(parents=True, exist_ok=True)

    from playwright.sync_api import sync_playwright

    pngs, problems = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        for name, doc in build_slides(t):
            f = out / f"{name}.html"
            f.write_text(doc, encoding="utf-8")
            page.goto(f.resolve().as_uri())
            page.wait_for_load_state("networkidle")
            # overflow check: content taller than the slide = too much text for one slide
            over = page.evaluate("""() => { const m = document.querySelector('main');
                const r = [...m.children].map(c => c.getBoundingClientRect());
                const used = Math.max(...r.map(x => x.bottom)) - Math.min(...r.map(x => x.top));
                return Math.max(0, Math.ceil(used - m.clientHeight)); }""")
            wide = page.evaluate("() => Math.max(0, ...[...document.querySelectorAll('pre')].map(p => p.scrollWidth - p.clientWidth))")
            if over > 0 or wide > 0:
                problems.append(f"'{SLIDE_FIELD[name]}' slide: {over}px too tall, {wide}px of code too wide")
            png = out / f"{name}.png"
            page.screenshot(path=str(png))
            pngs.append(png)
            # Instagram's publishing API only accepts JPEG
            page.screenshot(path=str(out / f"{name}.jpg"), type="jpeg", quality=95)
            if not keep_html:
                f.unlink()
        browser.close()

    from PIL import Image
    imgs = [Image.open(x).convert("RGB") for x in pngs]
    imgs[0].save(out / "carousel-linkedin.pdf", save_all=True, append_images=imgs[1:])
    (out / "caption.txt").write_text(t.get("caption", ""), encoding="utf-8")
    return out, problems


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("topic_json")
    ap.add_argument("--out", default="out")
    ap.add_argument("--html", action="store_true", help="keep the HTML files")
    ap.add_argument("--strict", action="store_true", help="exit with code 3 if any slide overflows")
    args = ap.parse_args()

    t = json.loads(Path(args.topic_json).read_text(encoding="utf-8"))
    out, problems = render_topic(t, args.out, args.html)
    print(f"Wrote 6 slides (PNG + JPG), PDF and caption to {out}")
    print(f"OUT_DIR={out}")
    for pr in problems:
        print("WARNING", pr, file=sys.stderr)
    if problems and args.strict:
        sys.exit(3)


if __name__ == "__main__":
    main()
