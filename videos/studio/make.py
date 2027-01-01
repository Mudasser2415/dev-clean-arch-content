"""Make one Reel.   python make.py stories/<name> voice|stills|video
"video" makes two files: <name>.mp4 for Instagram and <name>-yt.mp4 for YouTube, whose last line and end card ask people to subscribe.
Add --yt to voice or stills to see only the YouTube version.
A story folder holds story.json (lines, cues, caption) and story.js (visuals). See GUIDE.md."""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
YT='--yt' in sys.argv; sys.argv=[a for a in sys.argv if a!='--yt']
HERE=Path(__file__).parent.resolve(); S=(HERE/sys.argv[1]).resolve() if not Path(sys.argv[1]).is_absolute() else Path(sys.argv[1]); step=sys.argv[2]
W=S/('.work-yt' if YT else '.work'); W.mkdir(exist_ok=True); J=json.loads((S/'story.json').read_text('utf-8')); FPS=30
if YT:  # the last line: its own "yt" wording if given, otherwise "follow" becomes "subscribe"
    z=J['lines'][-1]; y=z.get('yt') or {k:z[k].replace('follow','subscribe') for k in('cap','say') if k in z}; z.pop('say',None); z.update(y)
    if 'instagram' in (z['cap']+z.get('say','')).lower() or 'subscribe' not in z['cap'].lower(): sys.exit('The last line needs a "yt" version that says subscribe and does not mention Instagram.')
MODEL=Path(os.getenv('KOKORO_DIR',HERE/'model'/'kokoro-multi-lang-v1_0'))
VOICE={'narrator':(3,1.04),'bot':(18,1.08)}
def voice():
    import sherpa_onnx as s
    m=str(MODEL)+'/'; t=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=m+'model.onnx',voices=m+'voices.bin',tokens=m+'tokens.txt',data_dir=m+'espeak-ng-data',lexicon=m+'lexicon-us-en.txt'),num_threads=2)))
    T=.15; sr=24000; out=[np.zeros(int(T*sr))]; r=[]
    for n,l in enumerate(J['lines']):
        sid,sp=VOICE[l.get('who','narrator')]; a=t.generate(l.get('say',l['cap']),sid=sid,speed=sp); x=np.array(a.samples); k=np.where(abs(x)>.01)[0]; x=x[max(0,k[0]-400):k[-1]+1500]
        g=3.1 if n==len(J['lines'])-1 else l.get('gap',.3); r.append(dict(id=l['id'],bot=l.get('who')=='bot',cap=l['cap'],s=round(T,3),e=round(T+len(x)/sr,3))); out+=[x,np.zeros(int(g*sr))]; T+=len(x)/sr+int(g*sr)/sr
    sf.write(W/'v.wav',np.concatenate(out),sr); (W/'t.json').write_text(json.dumps(dict(dur=T,lines=r,yt=YT)))
    for q in r: print(q['id'],q['s'],q['e'])
    print(f'total {T:.1f}s')
def mix():
    v,sr=sf.read(W/'v.wav'); d=json.loads((W/'t.json').read_text()); L={l['id']:l for l in d['lines']}; n=len(v); t=np.arange(n)/sr; fx=np.zeros(n); rng=np.random.default_rng(2)
    def tone(f,du=.5,dec=7): q=np.arange(int(du*sr))/sr; return (np.sin(2*np.pi*f*q)+.25*np.sin(4*np.pi*f*q))*np.exp(-q*dec)*np.minimum(1,q*300)
    def pop(): q=np.arange(int(.12*sr))/sr; return np.sin(2*np.pi*(520*q+1040*q*q))*np.exp(-q*28)*np.minimum(1,q*400)
    def whoosh(): m=int(.6*sr); return np.convolve(rng.normal(size=m),np.ones(14)/14,'same')*np.sin(np.linspace(0,np.pi,m))**2
    def boom(): q=np.arange(int(1.2*sr))/sr; return np.sin(2*np.pi*(46*q+6*(1-np.exp(-q*9))))*np.exp(-q*3.4)
    def tick(): q=np.arange(int(.03*sr))/sr; return (rng.normal(size=len(q))*.5+np.sin(2*np.pi*1200*q))*np.exp(-q*200)
    def bell(): q=np.arange(int(1.1*sr))/sr; return sum(np.sin(2*np.pi*f*q) for f in(1240,1610,2480))/3*(.55+.45*np.sign(np.sin(2*np.pi*17*q)))*np.minimum(1,(1.1-q)*8)
    def put(at,x,g): i=max(0,int(at*sr)); x=x[:max(0,n-i)]; fx[i:i+len(x)]+=g*x
    put(0,boom(),.3)
    for i in range(1,len(d['lines'])):
        if d['lines'][i]['id'][0]!=d['lines'][i-1]['id'][0]: put(d['lines'][i]['s']-.35,whoosh(),.22)
    for name,line,off in J.get('cues',[]):
        a=L[line]['s']+off
        if name=='pop': put(a,pop(),.13)
        elif name=='error': put(a,boom(),.38); put(a,tone(155),.12)
        elif name=='tick': put(a,tick(),.13)
        elif name=='bell': put(a,bell(),.07)
        elif name=='success': [put(a+i*.1,tone(f,.9,5),.06) for i,f in enumerate([523,659,784,1047])]
        elif name.startswith('step'): put(a,tone([523,659,784][int(name[4])-1],.5,8),.10)
        else: sys.exit(f'Unknown cue {name}')
    e=d['lines'][-1]['e']; [put(e+.12+i*.1,tone(f,.9,5),.09) for i,f in enumerate([659,988])]
    def pad(fs,a,b): env=np.clip((t-a)/1.2,0,1)*np.clip((b-t)/1.2,0,1); return env*sum(np.sin(2*np.pi*f*t+.7*np.sin(.6*t+i*2)) for i,f in enumerate(fs))/len(fs)
    x=L['d1']['s']; m=.034*(pad([110,130.8,164.8,196],0,x+.4)+pad([130.8,164.8,196,293.7],x-.6,d['dur']+.6)); o=v+fx+m; sf.write(W/'mix.wav',o/max(1,abs(o).max()),sr)
def page(p):
    b=p.chromium.launch(channel='chrome',args=['--allow-file-access-from-files','--no-sandbox']); g=b.new_page(viewport=dict(width=1080,height=1920)); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)))
    f=HERE/f'.page-{S.name}{"-yt" if YT else ""}.html'; f.write_text((HERE/'engine.html').read_text('utf-8').replace('STORYFILE',os.path.relpath(S/'story.js',HERE)),'utf-8'); g.goto(f.as_uri())
    if errs: sys.exit('Page error: '+errs[0])
    g.evaluate('d=>init(d)',json.loads((W/'t.json').read_text())); return b,g
def stills():
    from playwright.sync_api import sync_playwright
    d=json.loads((W/'t.json').read_text()); L={l['id']:l for l in d['lines']}; ts=J.get('stills') or [[l['id'],round((l['e']-l['s'])*.85,2)] for l in d['lines']]+[[d['lines'][-1]['id'],d['lines'][-1]['e']-d['lines'][-1]['s']+1.5]]
    [f.unlink() for f in W.glob('s*.jpg')]
    with sync_playwright() as p:
        b,g=page(p)
        for i,(k,o) in enumerate(ts): g.evaluate('t=>draw(t)',L[k]['s']+o); g.screenshot(path=str(W/f's{i:02d}.jpg'),type='jpeg',quality=88)
        b.close()
    c=6; r=-(-len(ts)//c); subprocess.run(['ffmpeg','-y','-v','error','-i',str(W/'s%02d.jpg'),'-vf',f'scale=400:-1,tile={c}x{r}','-frames:v','1',str(W/'sheet.jpg')],check=True); print(W/'sheet.jpg')
def part(a,z):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b,g=page(p); o=W/f'p{a}.mp4'; c=['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-crf','18','-preset','veryfast','-threads','1',str(o)]
        f=subprocess.Popen(c,stdin=subprocess.PIPE)
        for i in range(a,z): g.evaluate('t=>draw(t)',i/FPS); f.stdin.write(g.screenshot(type='jpeg',quality=92))
        f.stdin.close(); b.close(); sys.exit(f.wait())
def video():
    mix(); n=int(json.loads((W/'t.json').read_text())['dur']*FPS); h=n//2; [f.unlink() for f in W.glob('p*.mp4')]
    ps=[subprocess.Popen([sys.executable,__file__,str(S),'part',str(a),str(z)]+['--yt']*YT) for a,z in((0,h),(h,n))]
    if any([p.wait() for p in ps]): sys.exit('Rendering failed')
    (W/'l.txt').write_text(f'file p0.mp4\nfile p{h}.mp4\n'); out=S/f'{S.name}{"-yt" if YT else ""}.mp4'
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(W/'l.txt'),'-i',str(W/'mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(out)],check=True); print(out)
    if not YT: [subprocess.run([sys.executable,__file__,str(S),k,'--yt'],check=True) for k in('voice','video')]
{'voice':voice,'stills':stills,'video':video,'part':lambda:part(int(sys.argv[3]),int(sys.argv[4]))}[step]()
