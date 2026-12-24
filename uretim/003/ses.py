# Agir, derin anlatim: Supertonic 3 ses 9, yavas; yarim ton asagi + satir zamanlari. ses.py MODEL cikti.wav
import sys,glob,json,numpy as np,sherpa_onnx as so,subprocess
from scipy.io import wavfile
d=sys.argv[1]+'/';D=59.8
T=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(d+'duration_predictor.int8.onnx',d+'text_encoder.int8.onnx',d+'vector_estimator.int8.onnx',d+'vocoder.int8.onnx',d+'tts.json',d+'unicode_indexer.bin',d+'voice.bin'),num_threads=2)))
S=T.sample_rate;out=np.zeros(int(D*S))
for a,mx,l in json.load(open('satirlar.json')):
    c=so.GenerationConfig();c.sid=9;c.num_steps=20;c.speed=.80;c.extra={'lang':'tr'};x=np.array(T.generate(l,c).samples)
    e=np.where(abs(x)>.02)[0];x=x[max(0,e[0]-300):e[-1]+2500];n=len(x)/S;print(a,round(n,2),mx,'TASTI' if n>mx else '',l);i=int(a*S);x=x/np.sqrt((x[abs(x)>.02]**2).mean())*.13;x=x[:len(out)-i];out[i:i+len(x)]+=x
wavfile.write('/tmp/_s.wav',S,(np.clip(out,-1,1)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_s.wav','-af','rubberband=pitch=0.955:formant=shifted',sys.argv[2]],check=True)
