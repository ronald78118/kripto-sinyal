# Seslendirme: piper-tts + CC0 lisansli "fahrettin" sesi. Kullanim: voice.py MODEL.onnx satirlar.json cikti.wav SURE
# satirlar.json: [[baslangic_sn, azami_sure_sn, "metin"], ...]
import sys,json,numpy as np,wave
from piper import PiperVoice,SynthesisConfig
m,j,o,D=sys.argv[1:5];V=PiperVoice.load(m);S=22050;out=np.zeros(int(float(D)*S),np.float32)
for a,mx,l in json.load(open(j)):
    g=lambda k:np.concatenate([c.audio_float_array for c in V.synthesize(l,SynthesisConfig(length_scale=k))])
    k=1.1;x=g(k)
    while len(x)/S>mx and k>.8:k-=.05;x=g(k)
    if len(x)/S>mx:sys.exit(f'Metin cok uzun: {l} ({len(x)/S:.2f}>{mx})')
    i=int(a*S);x=x[:len(out)-i]/max(.01,abs(x).max())*.85;out[i:i+len(x)]+=x;print(a,round(len(x)/S,2),round(k,2),l)
w=wave.open(o,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
