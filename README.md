# @dev.clean.arch carousel kit (multi-track)

Every topic becomes 6 Instagram slides (1080×1350) plus a PDF version for LinkedIn and a ready-made caption:

| # | Slide |
|---|---|
| 1 | Cover |
| 2 | Definition |
| 3 | Real-world example (analogy + production code) |
| 4 | Bad vs good code |
| 5 | Interview question (answer, fix, follow-up) |
| 6 | Call to action (follow, comment EBOOK) |

GitHub Actions posts the next topic in the queue to Instagram every day. It's free and uses only the official Instagram API.

---

## One-time setup (about 30 minutes)

### 1. Switch Instagram to a professional account
In the Instagram app, go to Settings → Account type and tools → Switch to professional account, and choose **Creator** or **Business**. The publishing API only works with professional accounts.

### 2. Put this kit on GitHub
Create a **public** repository, for example `dev-clean-arch-content`, and upload everything in this folder, including `.github/`.
It must be public because Instagram downloads the slide images from the repository's public links.

### 3. Get an Instagram API token
1. Go to developers.facebook.com, log in, and choose **Create app**. For the use case, pick the Instagram API option ("Manage messaging & content on Instagram").
2. Under **API setup with Instagram login**, add your @dev.clean.arch account and generate an access token. Make sure it includes the `instagram_business_content_publish` permission.
3. Copy two things: the **Instagram user ID** shown next to the account, and the **access token**.

Never paste the token in a chat, an email or a code file. It goes only into GitHub Secrets (next step).

### 4. Add the secrets to GitHub
In the repository, go to Settings → Secrets and variables → Actions → New repository secret, and add:
- `IG_USER_ID`: your Instagram user ID
- `IG_ACCESS_TOKEN`: your access token

### 5. Test it
In the repository, open the **Actions** tab, select **Daily Instagram carousel**, and click **Run workflow**.
After about 3 minutes, the async/await carousel should appear on your Instagram profile.

After that, it runs automatically every day at **6:53 pm IST**. To change the time, edit the `cron` line in `.github/workflows/daily-post.yml`; the cron time is in UTC.

---

## How posting works (fully automatic, every morning)

The workflow runs every day at **9:23 am IST**. Each run:

1. **Picks the track** for that weekday from `tracks.json`:

   | Day | Track |
   |---|---|
   | Mon | JavaScript & React / TypeScript (alternate weeks) |
   | Tue | C# & .NET / Microservices (alternate weeks) |
   | Wed | Python & FastAPI |
   | Thu | SQL Server / AWS Cloud / DevOps (rotating weekly) |
   | Fri | Gen AI & LLMs |
   | Sat | AI Tools (Claude, ChatGPT) |
   | Sun | Agentic AI |

2. **Picks the next topic** in that track: a hand-written JSON in `topics/queue/<track>/` first, otherwise the next line of `topics/<track>.txt`. Each list is ordered from basic to advanced.
3. **Writes the carousel with AI** (free GitHub Models, `openai/gpt-4.1`) in that track's language: C#, JavaScript/JSX, TypeScript, Python, T-SQL and so on.
4. **Checks the result:** every field is present, code lines fit, and each slide is rendered and measured. If anything is too long, the AI fixes it (up to 4 tries). If it still fails, that slot is skipped and GitHub emails you.
5. **Publishes** to Instagram and records it in `topics/posted.txt` (date | track | topic).

If a track runs out of topics, its days use the track with the most topics left, so posting never stops while topics remain. To see what's left, run `python generate.py status`.

**Change the plan:** edit `schedule` in `tracks.json`. Track ids: dotnet, microservices, js-react, typescript, python, sql, genai, agentic, aitools, aws, devops.
**Change one date only:** add it under `overrides` in `tracks.json`, e.g. `"2027-01-02": "microservices"`.
**Change topics:** edit `topics/<track>.txt`. Add, delete or reorder lines.
**Post a specific track now:** in the Actions tab, click Run workflow and type the track id.
**Better writing:** add an `ANTHROPIC_API_KEY` repository secret (paid per use) to switch from GitHub Models to Claude.

## Maintenance

- **Renew the token every 60 days.** Long-lived Instagram tokens expire. Generate a new one in the Meta app and update the `IG_ACCESS_TOKEN` secret. Set a phone reminder.
- **Check your daily limit:** Instagram allows a limited number of API posts per 24 hours, and a carousel counts as one post. One post a day is far below the limit.
- **If a post fails:** open the failed run in the Actions tab. The error message from Instagram is printed there. The topic stays in the queue, so it's retried the next day.

## Running it on your own computer

    pip install playwright pygments pillow
    python -m playwright install chromium
    python render.py topics/queue/001-async-await.json      # creates slides in out/
    python publish.py out/async-await-in-c --dry-run        # shows what would be posted

## Customize
- Change colors and the code theme in the `BRAND` block at the top of `render.py`.
- Change your handle and caption in each topic JSON.
