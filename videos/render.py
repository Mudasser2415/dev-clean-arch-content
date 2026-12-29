"""Render code-tip videos.  python render.py <id> [<id>...]   |   --stills for a quick look."""
import json, re, subprocess, sys, shutil
from pathlib import Path
import numpy as np, soundfile as sf, sherpa_onnx
from playwright.sync_api import sync_playwright
HERE = Path(__file__).parent.resolve(); OUT = HERE/'out'; TMP = HERE/'.tmp'
MODEL = HERE/'model'/'kokoro-multi-lang-v1_0'; FPS = 30
# How words should be SPOKEN (captions keep the normal spelling). Add your own here.
SAY = [(r'\bidempotency\b', 'eye-dem-potency'), (r'\bC#', 'C sharp'), (r'\bSQL\b', 'sequel'), (r'\bEF Core\b', 'E F core'), (r'\bDTO\b', 'D T O'),
       (r'\bIEnumerable\b', 'I enumerable'), (r'\bIQueryable\b', 'I queryable'), (r'\bIChatClient\b', 'I chat client'),
       (r'\bIHttpClientFactory\b', 'I HTTP client factory'), (r'\bHttpClient\b', 'HTTP client'), (r'\bDbContext\b', 'D B context'),
       (r'\bAsNoTracking\b', 'as no tracking'), (r'\bStringBuilder\b', 'string builder'), (r'\bOrderDate\b', 'order date'),
       (r'\.NET\b', 'dot net'), (r'\b401\b', 'four oh one'), (r'\b403\b', 'four oh three'), (r'\bRAG\b', 'rag'), (r'\bSELECT\b', 'select')]
def say(s):
    for a, b in SAY: s = re.sub(a, b, s)
    return s
def tts():
    m = str(MODEL)+'/'
    k = sherpa_onnx.OfflineTtsKokoroModelConfig(model=m+'model.onnx', voices=m+'voices.bin', tokens=m+'tokens.txt', data_dir=m+'espeak-ng-data', lexicon=m+'lexicon-us-en.txt')
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=k, num_threads=2)))
def voice(engine, tip, wav):
    out, T, lines, sr = [np.zeros(3600)], .15, [], 24000
    vo = tip['vo']
    for i, l in enumerate(vo):
        a = engine.generate(say(l['text']), sid=16, speed=1.05); x = np.array(a.samples); sr = a.sample_rate
        n = np.where(abs(x) > .01)[0]; x = x[max(0, n[0]-400):n[-1]+1500]
        gap = 1.2 if i == len(vo)-1 else .5 if vo[i+1]['p'] != l['p'] else .22
        lines.append(dict(l, s=T, e=T+len(x)/sr)); out += [x, np.zeros(int(gap*sr))]; T += len(x)/sr+int(gap*sr)/sr
    sf.write(wav, np.concatenate(out), sr); return dict(dur=T, lines=lines)
def main():
    stills = '--stills' in sys.argv; ids = [a for a in sys.argv[1:] if not a.startswith('--')]
    tips = {t['id']: t for t in json.loads((HERE/'tips.json').read_text('utf-8'))}
    missing = [i for i in ids if i not in tips]
    if missing: sys.exit(f'Not in tips.json: {missing}')
    OUT.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True); engine = tts()
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--allow-file-access-from-files', '--no-sandbox'])
        for i in ids:
            tip = tips[i]; wav = TMP/f'{i}.wav'; tm = voice(engine, tip, wav)
            pg = b.new_page(viewport=dict(width=1080, height=1920)); pg.goto((HERE/'template.html').as_uri())
            pg.evaluate("Promise.all(['500 40px JB','700 40px JB','600 40px IN','800 40px IN'].map(f=>document.fonts.load(f)))")
            pg.evaluate('([d,t])=>init(d,t)', [tip, tm])
            if stills:
                L = tm['lines']; g = next(l for l in L if l['p'] == 'g'); bl = [l for l in L if l['p'] == 'b'][-1]
                for k, t in enumerate([bl['e'], g['e']+.6, L[-1]['e']]):
                    pg.evaluate('t=>draw(t)', t); pg.screenshot(path=str(TMP/f'{i}-{k}.jpg'), type='jpeg', quality=85)
            else:
                tmp = TMP/f'{i}.mp4'
                cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-i', str(wav),
                       '-af', 'loudnorm=I=-14:TP=-1.5,aresample=48000', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                       '-g', '60', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', '-shortest', str(tmp)]
                f = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                for n in range(int(tm['dur']*FPS)):
                    pg.evaluate('t=>draw(t)', n/FPS); f.stdin.write(pg.screenshot(type='jpeg', quality=92))
                f.stdin.close()
                if f.wait(): sys.exit(f'ffmpeg failed for {i}')
                shutil.move(tmp, OUT/f'{i}.mp4')
            pg.close(); print(f"{i}: {tm['dur']:.1f}s", flush=True)
        b.close()
if __name__ == '__main__': main()
