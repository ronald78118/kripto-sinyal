# Ozgun muzik ve efektler (tamami hesapla uretilir). Kullanim: muzik.py ses.wav cikti.wav
import numpy as np,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
S=44100;D=43.0;N=int(D*S);t=np.arange(N)/S;r=np.random.default_rng(22);L=np.zeros((N,2));WET=np.zeros((N,2))
def fl(x,f,b='low',o=2):return sosfilt(butter(o,f,b,fs=S,output='sos'),x)
def put(B,x,a,g=1,p=0):
    i=int(a*S)
    if i>=N:return
    x=x[:N-i];B[i:i+len(x),0]+=x*g*(1-p)**.5;B[i:i+len(x),1]+=x*g*(1+p)**.5
def env(n,a,b):u=np.arange(n)/S;return np.minimum(1,np.minimum(u/a,(n/S-u)/b)).clip(0)
def bow(f,d,g,a,p=0):
    n=int(d*S);u=np.arange(n)/S;v=1+.0025*np.sin(2*np.pi*5.1*u+f);x=sum(np.sin(2*np.pi*f*k*np.cumsum(v)/S*(1+q))/k**1.7 for k in range(1,9) for q in(-.0016,.0017));put(L,fl(x,min(3200,f*7))*env(n,1.4,1.6),a,g*.4,p);put(WET,x*env(n,1.4,1.6),a,g*.3,-p)
def bell(f,a,g,p=0):
    u=np.arange(int(4*S))/S;x=sum(np.sin(2*np.pi*f*k*u)*np.exp(-u*d)*h for k,d,h in((1,1.3,1),(2.003,2.1,.45),(3.01,3.4,.2),(5.4,6,.08)))*np.minimum(1,u/.004);put(L,x,a,g*.6,p);put(WET,x,a,g*.8,-p)
D2,F2,G2,A2,Bb=73.42,87.31,98.,110.,116.54
for a,d,ch in((3.0,7.4,(D2*2,A2*2,F2*4)),(9.8,6,(D2,A2,D2*2)),(15.2,5.4,(Bb,F2*2,D2*4)),(19.8,5.8,(G2,Bb*2,D2*4)),(24.8,5.6,(D2,A2*2,F2*4)),(29.6,6.2,(Bb,D2*4,F2*4)),(35,5.2,(F2,A2*2,D2*4)),(39.2,3.8,(D2,A2*2,D2*4,F2*4))):
    for j,f in enumerate(ch):bow(f,min(d,D-a),.055,a,(-.5,.4,.1,-.2)[j])
M=(587.3,698.5,880,659.3,587.3,466.2,523.3,440)
for k,a in enumerate((12.4,13.9,16.0,17.6,20.4,22.4,25.6,27.4,30.4,32.2,35.6,37.2,39.6,41.0)):bell(M[k%8],a,.10,.5*(-1)**k)
# saat: isik gelene kadar hizlanan tik
a=3.6;k=0
while a<9.75:
    u=np.arange(int(.05*S))/S;put(L,(np.sin(2*np.pi*(2300 if k%2 else 1750)*u)*np.exp(-u*160)+fl(r.normal(size=len(u)),[2500,7000],'band')*np.exp(-u*220)*.6),a,.16,.2*(-1)**k);a+=.62-.40*((a-3.6)/6.2);k+=1
def boom(a,g,f=40):
    u=np.arange(int(3.5*S))/S;x=np.sin(2*np.pi*(f*u+9*(1-np.exp(-u*10))))*np.exp(-u*1.5)+fl(r.normal(size=len(u)),180)*np.exp(-u*3)*1.6;put(L,x,a,g);put(WET,x,a,g*.3)
boom(0,.5,46);boom(3.15,.75,36);boom(9.85,.9,34)
for c in(12.3,15.5,20,25,29.8,35.2,39.3):boom(c,.28,44)
u=np.arange(int(3.2*S))/S;fire=fl(r.normal(size=len(u)),420)*(1+.4*fl(r.normal(size=len(u)),6)*20).clip(.2,2)*np.interp(u,[0,1.2,3.0,3.2],[1,1,0,0]);put(L,fire,0,.9)
n=int(1.6*S);q=np.linspace(0,1,n);put(L,fl(r.normal(size=n),[300,2400],'band')*q**3,8.25,.55)
w=np.zeros(N)
for f,sp in((420,3.7),(760,5.9),(1250,2.9)):w+=fl(r.normal(size=N),[f*.85,f*1.15],'band')*(.5+.5*np.sin(2*np.pi*t/sp+f))**2
g=np.interp(t,[0,20,25,25.6,29.6,30.2,35,35.6,39,39.8,43],[0,0,.25,1,1,.12,.12,1,1,.25,.1]);put(L,w*g,0,.42,-.25);put(L,np.roll(w,9000)*g,0,.42,.25)
ir=r.normal(size=(int(3.4*S),2))*np.exp(-np.arange(int(3.4*S))/S*2.1)[:,None];ir=np.stack([fl(ir[:,k],3800) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
L+=np.stack([fftconvolve(WET[:,k],ir[:,k])[:N] for k in(0,1)],1)*.55
s,v=wavfile.read(sys.argv[1]);v=v.astype(float)/32768;v=np.interp(t,np.arange(len(v))/s,v);v=fl(v,75,'high');vr=np.stack([fftconvolve(v,ir[:,k]*np.exp(-np.arange(len(ir))/S*5))[:N] for k in(0,1)],1)*.05
e=np.sqrt(fl(v**2,3.5).clip(0));du=1-.66*np.clip(e/.06,0,1);du=sosfiltfilt(butter(1,2.5,fs=S,output='sos'),du)
L/=np.abs(L).max();o=np.tanh(L*.95)*.62*du[:,None]+v[:,None]*.92+vr;o*=np.interp(t,[0,.02,D-.5,D],[0,1,1,0])[:,None];o/=np.abs(o).max()/.95
wavfile.write(sys.argv[2],S,(o*32767).astype(np.int16))
