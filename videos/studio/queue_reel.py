"""python queue_reel.py <story-id>   Run ONLY after Mudasser approves the video in chat.
Uploads the video to the `reels` branch (one commit, only videos still waiting) and adds it to videos/queue.json as approved."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).parent.resolve(); ROOT=HERE.parents[1]; sid=sys.argv[1]; REPO='Mudasser2415/dev-clean-arch-content'
def g(*a,cwd=ROOT): return subprocess.run(['git',*a],cwd=cwd,check=True,capture_output=True,text=True).stdout.strip()
mp4=HERE/'stories'/sid/f'{sid}.mp4'; story=json.loads((HERE/'stories'/sid/'story.json').read_text('utf-8'))
ytf=mp4.with_name(f'{sid}-yt.mp4')
for f in(mp4,ytf):
    if not f.exists(): sys.exit(f'{f} not found')
if not story.get('caption'): sys.exit('story.json has no caption')
g('pull','--ff-only','origin','main'); Q=ROOT/'videos'/'queue.json'; q=json.loads(Q.read_text('utf-8'))
if any(x['id']==sid for x in q): sys.exit(f'{sid} is already in the queue')
url=lambda i:f'https://raw.githubusercontent.com/{REPO}/reels/{i}.mp4'
keep=[x['id'] for x in q if x['status']!='posted' and x.get('url')==url(x['id'])]
want=[x['id'] for x in q if x['status']=='posted' and x.get('youtube')!='uploaded' and x.get('url')==url(x['id'])]  # still needed for YouTube
with tempfile.TemporaryDirectory() as t:
    t=Path(t)
    has=subprocess.run(['git','fetch','origin','+reels:refs/remotes/origin/reels'],cwd=ROOT,capture_output=True).returncode==0
    if keep and not has: sys.exit('The queue needs videos from the reels branch, but it could not be read. Nothing changed.')
    for i in keep+want:  # their YouTube versions
        v=subprocess.run(['git','show',f'origin/reels:{i}-yt.mp4'],cwd=ROOT,capture_output=True)
        if v.returncode==0: (t/f'{i}-yt.mp4').write_bytes(v.stdout)
    for i in keep: (t/f'{i}.mp4').write_bytes(subprocess.run(['git','show',f'origin/reels:{i}.mp4'],cwd=ROOT,check=True,capture_output=True).stdout)
    for i in want:
        v=subprocess.run(['git','show',f'origin/reels:{i}.mp4'],cwd=ROOT,capture_output=True)
        if v.returncode==0: (t/f'{i}.mp4').write_bytes(v.stdout)
    shutil.copy(mp4,t/mp4.name); shutil.copy(ytf,t/ytf.name); idx=dict(os.environ,GIT_INDEX_FILE=str(t/'.idx'),GIT_WORK_TREE=str(t),GIT_DIR=g('rev-parse','--absolute-git-dir'))
    r=lambda *a:subprocess.run(['git',*a],cwd=t,env=idx,check=True,capture_output=True,text=True).stdout.strip()
    r('add','-f',*[f.name for f in t.glob('*.mp4')]); c=r('commit-tree',r('write-tree'),'-m','Reels waiting to be posted'); g('push','--force','origin',f'{c}:refs/heads/reels')
q.append(dict(id=sid,status='approved',url=url(sid),youtube_url=url(sid+'-yt'),caption=story['caption'])); Q.write_text(json.dumps(q,indent=1,ensure_ascii=False)+'\n','utf-8')
C=HERE/'calendar.json'; cal=json.loads(C.read_text('utf-8')); [x.update(status='queued') for x in cal if x['id']==sid]; C.write_text('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in cal)+'\n]\n','utf-8')
g('add','videos'); g('commit','-m',f'Queue reel {sid}'); g('push','origin','HEAD:main'); print('queued',sid,url(sid))
