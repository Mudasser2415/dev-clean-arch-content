"""Publish the next approved video as an Instagram Reel.
python post.py --dry-run   shows what would be posted and changes nothing."""
import calendar, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
HERE = Path(__file__).parent.resolve(); QUEUE = HERE/'queue.json'
DRY = '--dry-run' in sys.argv
ONLY = os.getenv('ONLY_ID', '')  # post this one video, or nothing
HOST = os.getenv('GRAPH_HOST', 'https://graph.instagram.com').rstrip('/')
POLL = float(os.getenv('POLL_SECONDS', '20'))
def load(): return json.loads(QUEUE.read_text('utf-8'))
def save(q): QUEUE.write_text(json.dumps(q, indent=1, ensure_ascii=False)+'\n', 'utf-8')
def commit(msg):
    if os.getenv('GITHUB_ACTIONS') != 'true': return
    for c in (['git', 'add', str(QUEUE)], ['git', 'commit', '-m', msg], ['git', 'pull', '--rebase'], ['git', 'push']): subprocess.run(c, check=True, cwd=HERE)
def api(method, path, **params):
    data = urllib.parse.urlencode(params); url = f'{HOST}/{path}'
    req = urllib.request.Request(url if method == 'POST' else f'{url}?{data}', data=data.encode() if method == 'POST' else None, method=method,
                                 headers={'Authorization': f"Bearer {os.environ['IG_ACCESS_TOKEN']}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: sys.exit(f'Instagram refused {method} {path}: HTTP {e.code} {e.read().decode()[:500]}')
def main():
    q = load()
    stuck = [x['id'] for x in q if x['status'] == 'posting']
    if stuck: sys.exit(f'{stuck} stopped halfway last time. Check Instagram, then set the status to "posted" or "approved" in queue.json.')
    ist = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t+19800))
    today = [x['id'] for x in q if x.get('posted_at') and ist(calendar.timegm(time.strptime(x['posted_at'], '%Y-%m-%dT%H:%M:%SZ'))) == ist(time.time())]
    if os.getenv('GITHUB_EVENT_NAME') == 'schedule' and today: print(f'{today} already went out today (IST), so nothing was posted.'); return
    ready = [x for x in q if x['status'] == 'approved' and (x.get('url') or (HERE/'out'/f"{x['id']}.mp4").exists())]
    if not ready: sys.exit('Nothing to post: no approved video with a finished file. Approve more in queue.json.')
    if ONLY:
        ready = [x for x in ready if x['id'] == ONLY]
        if not ready: sys.exit(f'{ONLY} is not approved and ready, so nothing was posted.')
    item = ready[0]; print(f"Next: {item['id']}  ({len(ready)-1} more ready after this)")
    if len(ready) <= 3: print(f'::warning::Only {len(ready)} approved videos left, including this one.')
    if DRY: print(item['caption']); return
    url = item.get('url') or f"{os.environ['PUBLIC_BASE_URL'].rstrip('/')}/{item['id']}.mp4"
    try: urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=30)
    except Exception as e: sys.exit(f'Instagram will not be able to download {url}: {e}')
    ig = os.environ['IG_USER_ID']
    cid = api('POST', f'{ig}/media', media_type='REELS', video_url=url, caption=item['caption'], share_to_feed='true')['id']
    for _ in range(30):
        s = api('GET', cid, fields='status_code').get('status_code')
        if s == 'FINISHED': break
        if s in ('ERROR', 'EXPIRED'): sys.exit(f'Instagram could not process the video: {s}')
        time.sleep(POLL)
    else: sys.exit('Instagram is still processing the video. Nothing was published; it will be tried again on the next run.')
    # Saved BEFORE publishing, so a crash can never post the same video twice.
    item['status'] = 'posting'; save(q); commit(f"Posting {item['id']}")
    item['media_id'] = api('POST', f'{ig}/media_publish', creation_id=cid)['id']
    item['status'] = 'posted'; item['posted_at'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); save(q); commit(f"Posted {item['id']}")
    print('Posted', item['id'])
if __name__ == '__main__': main()
