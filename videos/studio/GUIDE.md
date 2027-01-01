# Reel studio for @dev.clean.arch

How to make one Reel in the approved 3D style. Working example: `stories/new-year-sale`.

## Steps
1. `bash setup.sh` once per workspace.
2. Take the story from `calendar.json`. Create `stories/<id>/story.json` and `story.js`.
3. `python make.py stories/<id> voice`, then `python check_voice.py stories/<id>` (reads the speech back as text; fix words it mishears by changing `say`, never `cap`).
4. `python make.py stories/<id> stills`. LOOK at `.work/sheet.jpg` and fix every flaw. Repeat until clean.
5. `python make.py stories/<id> video` (about 4 minutes). Check 4 to 6 frames of the finished file and its length.
6. Send the video and caption to Mudasser for approval. Nothing is queued or posted before he approves.
7. After approval only: `python queue_reel.py <id>`.

## Story shape (45 to 60 seconds, 14 or so short lines)
- **a** hook: the surprising result, in one sentence
- **b** real-world example with a person or company (invented) and concrete numbers
- **c** the problem: why it happened
- **d** the solution: d1 introduces it, d2, d3 and d4 are three steps
- **e** the fix in code: before and after, at most 11 lines of about 38 characters
- **f** the same situation again, now working
- **g** one line that ends with "follow for more"; the @dev.clean.arch card appears by itself
- **YouTube version:** `make.py ... video` also makes `<id>-yt.mp4`. "follow" becomes "subscribe" and the card shows the channel, Dev Clean Arch (@dev_clean_arch_ai). If the last line mentions Instagram or a comment keyword, give it `"yt": {"cap": ..., "say": ...}`, and hide Instagram-only visuals in `story.js` with `STORY.yt`. Check and send BOTH videos for approval

Plain, short, spoken English for Indian and global developers. Rupee amounts in Indian format. The last screen's `sub` text must say it is an example story. Never use real companies, people, logos or characters. Never claim measured results that were not measured.

**Accuracy comes first.** Run the before and after code (or the logic behind it) and confirm the story's numbers and cause are right. Look up anything that may have changed (AWS, AI libraries, Kubernetes) in official docs.

## Bad vs good code style (e-book Reels)
For calendar entries with `"style": "bad-vs-good"`. Entries without `style` keep the story shape above. Working example: `stories/out-of-connections`. About 45 seconds, 10 or so lines.
- **a** hook: the damage first, with the bad line of code on screen
- **b** real-world example with an invented person or app, then the failure
- **c** the bad code: 2 to 4 lines, red "Bad code" badge, the bad line highlighted, a one-line note
- **p** why it is bad, as a moving picture (not more code)
- **d** the good code: green "Good code" badge, then why it is good
- **f** proof: bad and good side by side. Only numbers from a test that was really run, labelled as such; if nothing was measured, show the behaviour instead
- **g** the e-book ending

**Ending on Instagram:** if the book for this track has `"live": true` in `tracks.json` AND Mudasser has confirmed that its ManyChat keyword works, show the book cover (`bg/book-csharp.png`) and "Comment CSHARP for free chapters". Otherwise show no keyword in the video, the voice-over or the caption, and end with "follow for more".
As of 1 Jan 2027 ManyChat is NOT set up yet for CSHARP. Ask Mudasser before queueing any Reel that uses a keyword.

**Ending on YouTube:** never a comment keyword. Give the last line a `yt` version that says "Subscribe for more", and use `STORY.yt` in `story.js` to replace the keyword box with a fact printed on the book cover. Always make and send both videos.

**out-of-connections (11 Jan)** is made, but not approved for posting. Videos are not stored in this repo: run the `voice` and `video` steps to make both files again, and run `queue_reel.py` only after he approves.

## story.json
- `lines`: `id`, `cap` (caption), optional `say` (how to speak it: "six thirty P M", "U T C", "A P I" if needed), `gap` seconds after it, `who: "bot"` for the second voice
- `cues`: `[sound, lineId, secondsAfterLineStart]`; sounds: pop, error, tick, bell, success, step1, step2, step3
- `caption`: hook line, 2 to 4 short lines, a question, "Follow @dev.clean.arch for more.", 5 hashtags

## story.js
`STORY.scenes`: one per letter: `{id, bg, dust, shade}`. `shade`: `story` (bright 3D scene, dark bottom), `code`, or leave out for a darker top.
`STORY.draw.<letter>(c)` returns `{h, o, rb, bo}`: HTML, HTML in front of the robot, robot `[0 confused | 1 happy, left, top, width, talking|'dizzy']`, HTML that moves with the background.
`c.t` time, `c.st` seconds in the scene, `c.k('b2',1.5)` seconds since 1.5 s after line b2 started.
Helpers in `engine.html`: `title, pop, div, box, phone, msg, dots, cards, codeWin, inr, es, bk, io, cl`.

Canvas 1080x1920. Lay content out between y 150 and 1420 as before; the engine scales it to end near y 1210. Captions sit at y 1226 to 1430, x 80 to 920, because the Instagram and YouTube apps cover everything below y 1430 and the right edge (x 930+) below y 1170. Never move captions lower.

## Backgrounds in `bg/` (`_b` = blurred)
desk (broken headphones, night city) · bill (printer with an endless receipt) · clock (New Year alarm clock and gifts; face centre 620,1076, radius 350) · shelf0/shelf1 (empty/full library) · rack0/rack1 (red/teal server room)

Problem scenes use red (`rack0`, `shelf0`), solution scenes teal (`rack1`, `shelf1`). The hook needs an object that fits the story. Prefer an existing background. For a new one, `pip install bpy` (about 400 MB), add a scene to `scenes2.py`, preview with `OUT=/tmp python scenes2.py <name> .4 24`, then render at `1.0 52` and save as 1240x2200 JPG plus a `gblur=sigma=17` copy. Vary hooks and layouts so the videos do not look the same.
