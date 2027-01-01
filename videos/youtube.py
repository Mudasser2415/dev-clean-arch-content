"""Upload Reels that are already on Instagram to YouTube as Shorts.
python youtube.py --dry-run   shows what would be uploaded and changes nothing.
Each run uploads the newest Reel that is not on YouTube yet, then one older one (a missed day or an old Reel)."""
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
HERE = Path(__file__).parent.resolve(); QUEUE = HERE/'queue.json'
DRY = '--dry-run' in sys.argv
ONLY = os.getenv('ONLY_ID', '')                  # upload this one video, or nothing
PRIVACY = os.getenv('YT_PRIVACY') or 'public'    # public, unlisted or private
TOKEN_URL = os.getenv('YT_TOKEN_URL', 'https://oauth2.googleapis.com/token')
UPLOAD_URL = os.getenv('YT_UPLOAD_URL', 'https://www.googleapis.com/upload/youtube/v3/videos')
FOOTER = 'Subscribe for a new story every day.\nInstagram: @dev.clean.arch\nE-books: see the links on the channel page.'

class Refused(Exception): pass   # YouTube answered "no", so nothing was uploaded
def load(): return json.loads(QUEUE.read_text('utf-8'))
def save(q): QUEUE.write_text(json.dumps(q, indent=1, ensure_ascii=False)+'\n', 'utf-8')
def commit(msg):
    if os.getenv('GITHUB_ACTIONS') != 'true': return
    for c in (['git', 'add', str(QUEUE)], ['git', 'commit', '-m', msg], ['git', 'pull', '--rebase'], ['git', 'push']): subprocess.run(c, check=True, cwd=HERE)
def call(req, timeout=60):
    try: return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        text = e.read().decode(errors='replace')[:600]
        if 'invalid_grant' in text: text += '\nThe YouTube login has expired. Make a new refresh token and update YT_REFRESH_TOKEN.'
        if e.code < 500: raise Refused(f'HTTP {e.code} {text}')
        raise

def details(item):
    """Title, description and tags from the Instagram caption. "youtube_title" in queue.json wins if present."""
    lines = item['caption'].split('\n')
    tags = re.findall(r'#(\w+)', item['caption'])
    title = item.get('youtube_title') or lines[0]
    title = re.sub(r'[\U0001F000-\U0001FAFF\u2600-\u27BF\u23E9-\u23FA\uFE0F<>]', '', title).strip()
    if len(title) > 100: title = title[:97].rsplit(' ', 1)[0]+'...'
    # Drop lines that only make sense on Instagram: "Follow @...", and "Comment KEYWORD" (ManyChat does not work here).
    body = [re.sub(r'\s*Follow @dev\.clean\.arch[^.]*(for more)?\.?', '', l) if 'Follow @' in l else l for l in lines]
    body = [l for l in body if not re.search(r'\b[Cc]omment\s+["“\'‘]?[A-Z]{2,}\b', l) and not re.fullmatch(r'\s*(#\w+\s*)+', l)]
    text = re.sub(r'\n{3,}', '\n\n', '\n'.join(body)).strip()
    text = f"{text}\n\n{FOOTER}\n\n{' '.join('#'+t for t in tags)}".replace('<', '').replace('>', '')
    return title, text[:4900], tags

def video(item):
    f = HERE/'out'/f"{item['id']}.mp4"
    url = item.get('youtube_url') or item.get('url')   # youtube_url: the version that says "subscribe"
    if f.exists() and not item.get('youtube_url'): return f.read_bytes()
    if not url: return None
    try:
        with urllib.request.urlopen(url, timeout=120) as r: return r.read()
    except Exception as e: print(f"::warning::{item['id']}: the video file could not be downloaded ({e})")

def login():
    data = urllib.parse.urlencode(dict(client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'],
                                       refresh_token=os.environ['YT_REFRESH_TOKEN'], grant_type='refresh_token')).encode()
    with call(urllib.request.Request(TOKEN_URL, data=data)) as r: return json.load(r)['access_token']

def upload(token, item, data):
    title, text, tags = details(item)
    meta = dict(snippet=dict(title=title, description=text, tags=tags, categoryId='28'),   # 28 = Science & Technology
                status=dict(privacyStatus=PRIVACY, selfDeclaredMadeForKids=False))
    head = {'Authorization': f'Bearer {token}'}
    with call(urllib.request.Request(f'{UPLOAD_URL}?uploadType=resumable&part=snippet,status', data=json.dumps(meta).encode(), method='POST',
              headers={**head, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(len(data))})) as r:
        place = r.headers['Location']
    with call(urllib.request.Request(place, data=data, method='PUT', headers={**head, 'Content-Type': 'video/mp4'}), 600) as r: return json.load(r)

def main():
    q = load()
    for x in q:
        if x.get('youtube') == 'uploading':
            print(f"::warning::{x['id']} stopped halfway. Check YouTube Studio, then in queue.json delete its \"youtube\" line to try again, or set it to \"uploaded\".")
    todo = [x for x in reversed(q) if x['status'] == 'posted' and not x.get('youtube')]
    if ONLY:
        todo = [x for x in todo if x['id'] == ONLY]
        if not todo: sys.exit(f'{ONLY} is not posted on Instagram yet, or is already on YouTube. Nothing was uploaded.')
    todo = todo[:1] + todo[1:][-1:]   # newest, then the oldest one still waiting
    if not todo: print('Everything is already on YouTube.'); return
    if DRY:
        for x in todo: t, d, _ = details(x); print(f"--- {x['id']} ({PRIVACY})\nTITLE: {t}\n{d}\n")
        return
    try: token = login()
    except Refused as e: sys.exit(f'YouTube login failed: {e}')
    failed = False
    for item in todo:
        data = video(item)
        if not data: failed = True; continue
        # Saved BEFORE uploading, so a crash can never upload the same video twice.
        item['youtube'] = 'uploading'; save(q); commit(f"YouTube: uploading {item['id']}")
        try: res = upload(token, item, data)
        except Refused as e:
            del item['youtube']; save(q); commit(f"YouTube: {item['id']} refused")
            sys.exit(f"YouTube refused {item['id']}: {e}")
        item['youtube'] = 'uploaded'; item['youtube_id'] = res['id']; save(q); commit(f"YouTube: uploaded {item['id']}")
        print(f"Uploaded {item['id']} to \"{res['snippet'].get('channelTitle')}\" as {res['status']['privacyStatus']}: https://youtube.com/shorts/{res['id']}")
    if failed: sys.exit('Some videos could not be downloaded; see the warnings above.')
if __name__ == '__main__': main()
