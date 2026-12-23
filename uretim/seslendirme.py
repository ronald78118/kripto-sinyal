# Seslendirme: Supertonic 3 (sherpa-onnx, BigScience Open RAIL-M: yapay ses oldugu aciklamada belirtilmeli).
# Kullanim: seslendirme.py MODEL_KLASORU satirlar.json cikti.wav SURE [SES_NO=9]
# satirlar.json: [[baslangic_sn, azami_sure_sn, "metin"], ...]  Sayilar yaziyla.
import sys,json,numpy as np,wave,sherpa_onnx as so
d,j,o,D=sys.argv[1:5];sid=int(sys.argv[5]) if len(sys.argv)>5 else 9;d+='/'
T=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(d+'duration_predictor.int8.onnx',d+'text_encoder.int8.onnx',d+'vector_estimator.int8.onnx',d+'vocoder.int8.onnx',d+'tts.json',d+'unicode_indexer.bin',d+'voice.bin'),num_threads=2)))
S=T.sample_rate;out=np.zeros(int(float(D)*S),np.float32)
for a,mx,l in json.load(open(j)):
    def g(k):
        c=so.GenerationConfig();c.sid=sid;c.num_steps=16;c.speed=k;c.extra={'lang':'tr'};return np.array(T.generate(l,c).samples,np.float32)
    k=1.;x=g(k)
    while len(x)/S>mx and k<1.2:k+=.05;x=g(k)
    if len(x)/S>mx:sys.exit(f'Metin uzun, kisalt: {l} ({len(x)/S:.2f}>{mx})')
    i=int(a*S);x=x[:len(out)-i]/max(.01,abs(x).max())*.85;out[i:i+len(x)]+=x;print(a,round(len(x)/S,2),round(k,2),l)
w=wave.open(o,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(S);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
