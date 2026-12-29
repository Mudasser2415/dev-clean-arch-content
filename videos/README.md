# Daily video for @dev.clean.arch

- `tips.json`: the scripts, code and captions for each code tip
- `queue.json`: the posting order. Each video is `draft`, `approved`, `posting` or `posted`
- `out/`: finished videos, named by id
- `render.py` + `template.html`: turn a tip into a video
- `post.py`: posts the first approved video that has a file in `out/`

## Set up once
1. Add these files to the repo on a new branch, test, then merge. Scheduled runs only start from the default branch.
2. Nothing to add: it uses the same `IG_USER_ID` and `IG_ACCESS_TOKEN` secrets as the carousel, and the same API address.
3. Keep the repo public. Instagram downloads each video from it.
4. Run "Post daily video" by hand with dry run on, then once with dry run off.
5. When happy, set the variable `VIDEO_POSTING` to `on`. Set it to `off` to pause.

## Every week
1. Run "Render videos" with that week's ids.
2. Watch them, then change `draft` to `approved` in `queue.json`.

If nothing is approved, the run fails, posts nothing, and GitHub notifies you according to your notification settings.
Story episodes are made separately: put the finished file in `out/` and add a caption in `queue.json`.
