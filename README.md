# @dev.clean.arch carousel kit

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

## Weekly routine (Sunday, about 20 minutes)

1. Paste `CLAUDE_PROMPT.md` into Claude and ask: *"Give me a week of topics: <topic 1>, <topic 2>, … <topic 7>"*.
2. **Review every slide's text and code.** You're the expert, and real review keeps the account trustworthy.
3. Save each JSON block in `topics/queue/` with a number in the filename so they post in order: `002-dependency-injection.json`, `003-ef-core-tracking.json`, and so on.
4. Optional: preview the slides on your computer first with `python render.py topics/queue/002-....json`.
5. Commit and push. The workflow posts one topic per day and moves it to `topics/done/`.

If the queue runs empty, the workflow skips that day and shows a warning in the Actions tab.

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
