import sys,json,glob,soundfile as sf,sherpa_onnx as s
from pathlib import Path
W=Path(sys.argv[1])/'.work';d=glob.glob(str(Path(__file__).parent/'model'/'sherpa-onnx-whisper*'))[0]+'/base.en-'
r=s.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2);x,sr=sf.read(W/'v.wav',dtype='float32')
for l in json.loads((W/'t.json').read_text())['lines']:
    st=r.create_stream();st.accept_waveform(sr,x[int(l['s']*sr):int(l['e']*sr)]);r.decode_stream(st);print(l['id'],st.result.text)
