# 006 ozgun muzik (tamami hesapla): yer alti ugultusu, do diyez minor kalin dronlar, buyuk davullar, cekicle ayni anda calan ors, kul sessizligi; sonda majore donen isik, gece cirtlaklari. muzik.py ses.wav cikti.wav
import numpy as np,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
S=44100;D=46.0;N=int(D*S);t=np.arange(N)/S;r=np.random.default_rng(61);L=np.zeros((N,2));WET=np.zeros((N,2))
def fl(x,f,b='low',o=2):return sosfilt(butter(o,f,b,fs=S,output='sos'),x)
def put(B,x,a,g=1,p=0):
    i=int(a*S);x=x[:max(0,N-i)];B[i:i+len(x),0]+=x*g*(1-p)**.5;B[i:i+len(x),1]+=x*g*(1+p)**.5
def env(n,a,b):u=np.arange(n)/S;return np.minimum(1,np.minimum(u/a,(n/S-u)/b)).clip(0)
def dron(f,a,d,g,p=0,ac=1.): # yayli/org karisimi kalin dron
    n=int(d*S);u=np.arange(n)/S;x=np.zeros(n)
    for q in(-.0038,-.0012,.0016,.0041):
        ph=2*np.pi*f*(1+q)*u+r.random()*6
        for k in range(1,13):x+=np.sin(k*ph+.3*np.sin(u*2*np.pi*(.13+.02*k)))/k**1.15
    o=np.sin(np.pi*np.clip(u/d,0,1))**1.5*ac;y=np.tanh((fl(x,f*2.5)*(1-.6*o)+fl(x,min(3000,f*9))*o)*.28)*env(n,1.3,1.5);put(L,y,a,g*.6,p);put(WET,y,a,g*.7,-p)
def cam(f,a,g,p=0,d=5.): # cam/can: hafif uyumsuz kismi sesler
    n=int(d*S);u=np.arange(n)/S;x=sum(np.sin(2*np.pi*f*m*u+r.random()*6)*np.exp(-u*c)*q for m,c,q in((1,.8,1),(2.005,1.2,.5),(2.99,1.9,.28),(4.21,2.6,.16),(5.43,3.6,.09)))*np.minimum(1,u/.012);put(L,x,a,g*.5,p);put(WET,x,a,g,-p)
def sesle(ns,a,g,p=0): # sozsuz ince ses
    d=sum(x[1] for x in ns);n=int(d*S);u=np.arange(n)/S;f=np.zeros(n);c=0
    for h,q in ns:f[int(c*S):int((c+q)*S)]=h;c+=q
    f[f==0]=ns[-1][0];f=sosfiltfilt(butter(1,4,fs=S,output='sos'),f,padtype='constant');vb=np.sin(2*np.pi*4.9*u)*.010*np.clip((u%2.)/1.2,0,1);ph=2*np.pi*np.cumsum(f*(1+vb))/S
    x=sum(np.sin(k*ph)/k**1.2 for k in range(1,16))+r.normal(size=n)*.12;y=sum(fl(x,[c_-w/2,c_+w/2],'band',1)*q for c_,w,q in((480,120,1.),(900,130,.55),(2600,240,.16)))+fl(x,500)*.22;y*=env(n,.5,1.1);y/=abs(y).max();put(L,y,a,g*.35,p);put(WET,y,a,g*1.1,-p)
def davul(a,g,f=44,p=0):
    n=int(2.8*S);u=np.arange(n)/S;x=np.sin(2*np.pi*(f*u+5*(1-np.exp(-u*15))))*np.exp(-u*2.3)+fl(r.normal(size=n),[70,600],'band')*np.exp(-u*15)*1.0+fl(r.normal(size=n),2600)*np.exp(-u*55)*.2;put(L,x,a,g,p);put(WET,x,a,g*.45,-p)
A1,B1,C2,D2,E2,F2,G2=55.0,61.74,65.41,73.42,82.41,87.31,98.0 # la, dorik renkler (Fa diyez = 92.5)
Fs=92.5
Bb1,A2,Bb2,C3,D3,Eb2=58.27,110.,116.54,130.81,146.83,77.78
def ors(a,g,p=0,f=311.): # ors: uyumsuz metal tinisi + govde
    n=int(3.6*S);u=np.arange(n)/S;x=sum(np.sin(2*np.pi*f*m_*u+r.random()*6)*np.exp(-u*c)*q for m_,c,q in((1,1.5,.8),(1.483,2.1,.6),(2.757,2.6,.7),(3.93,3.4,.5),(5.404,4.4,.42),(8.93,7,.3)))*np.minimum(1,u/.0015)+fl(r.normal(size=n),3000,'high')*np.exp(-u*70)*.8;put(L,x,a,g*.55,p);put(WET,x,a,g*.9,-p)
def gurle(a,g,p=0): # gok gurultusu
    n=int(4.6*S);u=np.arange(n)/S;q=fl(np.abs(r.normal(size=n)),7)/.8;x=(fl(r.normal(size=n),[28,170],'band')*3.0+fl(r.normal(size=n),[150,900],'band')*np.exp(-u*3.2)*.8)*(np.exp(-u*.95)*np.minimum(1,u/.03))*(.5+.9*q*(.6+.4*np.sin(u*9+a)));put(L,x,a,g,p);put(WET,x,a,g*.6,-p)
Cs,Ds,E_,Fs_,Gs,A_,B_=34.65,38.89,41.20,46.25,51.91,55.0,61.74
for a,d,ch in((0,5.4,(Cs,Cs*2,Gs*2,E_*4)),(4.8,5.6,(A_,E_*2,Cs*4)),(9.5,5.6,(Fs_,Cs*2,A_*2,Cs*4)),(14.3,4.8,(Cs,Gs,E_*2,Ds*4)),(18.3,5.4,(A_/2*1.,E_*2,B_*2)),(23.1,7.8,(Cs,Cs*2,Gs,Gs*2)),(30.3,5.2,(Fs_,Cs*2,A_*2)),(34.9,6.1,(A_/2,A_,E_*2,Cs*4,B_*4)),(40.3,5.7,(E_,B_,E_*2,Gs*4))):
    for j,f in enumerate(ch):dron(f,a,min(d,D-a),.17,(-.35,.3,.1,-.15,.2)[j],{0:1.4,14.3:1.35,23.1:1.3,34.9:1.35}.get(a,.65))
cs5,ds5,e5,fs5,gs5,a5,b5=554.37,622.25,659.26,739.99,830.61,880.,987.77
sesle([(gs5,1.5),(a5,.6),(gs5,1.8)],5.2,.13,.2)
sesle([(cs5,1.0),(e5,.9),(ds5,2.2)],10.1,.17,-.2)
sesle([(e5,1.5),(ds5,.7),(cs5,2.2)],19.0,.12,.25)
sesle([(a5,1.4),(gs5,.8),(e5,2.2)],30.9,.15,-.2)
sesle([(cs5,.9),(e5,.9),(a5,1.1),(b5,2.0)],35.4,.26,0)
sesle([(gs5,1.3),(b5,2.7)],41.3,.15,-.1)
for a,g in((0,1.15),(5.0,.35),(9.8,.8),(12.2,.5),(14.6,1.1),(18.6,.4),(21.0,.25),(23.4,.7),(30.6,.45),(33.0,.25),(35.2,1.05),(37.9,.5),(40.6,.6),(43.4,.3)):davul(a,g,37)
for a0,a1,g in((1.6,4.6,.34),(14.9,18.3,.40),(36.0,40.0,.30)):
    a=a0;k=0
    while a<a1:davul(a,g*(1 if k%4==0 else .5)*(.6+.4*(a-a0)/(a1-a0)),(48,64,55,70)[k%4],.35*(-1)**k);a+=(.60,.30,.30,.60)[k%4];k+=1
for i,v in enumerate((1.15,3.05,4.95,6.75)):ors(23.4+v,.62 if i!=1 else .5,.15*(-1)**i);davul(23.4+v,.85,41)
for a,g,p in((.55,.7,-.3),(2.05,.6,.3),(3.6,.6,-.2),(14.85,.9,-.3),(16.05,.9,.4),(17.35,1.0,-.1)):gurle(a,g,p)
# yer alti ugultusu (patlama), kul ruzgari, kar ruzgari, deniz, gece bocekleri
gu=np.interp(t,[0,4.8,5.1,9.6,10,14.4,14.6,18.5,18.8,23.3,23.6,30.4,30.8,35,35.4,40.4,40.8,46],[1.1,1.,.0,.0,.35,.45,1.25,1.1,.12,.12,.75,.8,.05,.05,.55,.45,.12,.12])
for s_,p in((1,-.7),(2,.7)):
    q=np.random.default_rng(s_).normal(size=N);x=fl(q,[24,130],'band')*2.4*(.75+.25*np.sin(2*np.pi*t*.7+s_))+fl(q,[130,700],'band')*.30*(.5+.5*np.abs(fl(np.random.default_rng(s_+5).normal(size=N),5))*18).clip(0,2);put(L,x*gu,0,.13,p)
    rz=np.interp(t,[0,4.9,5.2,9.6,18.3,18.9,23.2,23.5,30.4,30.9,35,35.3,46],[0,0,.25,0,0,.7,.7,.1,.1,1.25,1.2,.1,.05]);w=fl(np.random.default_rng(s_+20).normal(size=N),[260+90*s_,900],'band')*(.55+.45*np.sin(2*np.pi*t/3.7+s_*1.4))**1.4;put(L,w*rz,0,.20,p)
    dz=np.interp(t,[0,35.1,35.6,40.3,40.8,46],[0,0,1,1,0,0]);w=fl(np.random.default_rng(s_+30).normal(size=N),[180,2600],'band')*(.5+.5*np.sin(2*np.pi*t/4.6+s_))**2;put(L,w*dz,0,.13,p)
    bc=np.interp(t,[0,40.6,41.4,46],[0,0,1,1]);w=np.sin(2*np.pi*(4100+240*s_)*t)*np.clip(np.sin(2*np.pi*(23+s_)*t),0,1)*np.clip(np.sin(2*np.pi*t*(.9+.13*s_)+s_)*3,0,1);put(L,w*bc,0,.012,p)
for c in(9.8,14.6,23.4,35.2):n=int(1.7*S);put(L,fl(r.normal(size=n),[150,1500],'band')*np.linspace(0,1,n)**3,c-1.7,.30)
sb=np.sin(2*np.pi*Cs*t+1.2*np.sin(2*np.pi*.09*t))+.5*np.sin(2*np.pi*Cs*2.*t);sb=np.tanh(sb*1.4)*(.65+.35*np.sin(2*np.pi*t*.17))*np.interp(t,[0,4.8,5.4,9.8,14.6,18.6,23.4,30.6,35.2,40.6,41.4,46],[1.1,.8,.0,.6,1.1,.5,1.,.4,0,0,0,0]);put(L,fl(sb,230),0,.12)
n=int(5*S);ir=r.normal(size=(n,2))*np.exp(-np.arange(n)/S*1.35)[:,None];ir=np.stack([fl(ir[:,k],3800) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
L+=np.stack([fftconvolve(WET[:,k],ir[:,k])[:N] for k in(0,1)],1)*.62
s,v=wavfile.read(sys.argv[1]);v=(v if v.ndim==1 else v[:,0]).astype(float)/32768;v=np.interp(t,np.arange(len(v))/s,v,right=0);v=fl(v,65,'high');v=v+.35*fl(v,170);e=np.sqrt(fl(v**2,8).clip(0));v=v/(1+np.maximum(0,e/.10-1)*.45);v/=abs(v).max()
vr=np.stack([fftconvolve(np.r_[np.zeros(int(.03*S)),v][:N],ir[:,k]*np.exp(-np.arange(n)/S*1.2))[:N] for k in(0,1)],1)*.075
e=np.sqrt(fl(v**2,3.5).clip(0));du=sosfiltfilt(butter(1,2.5,fs=S,output='sos'),1-.64*np.clip(e/.07,0,1))
L/=np.percentile(abs(L),99.9);M_=np.tanh(L*.8)*.70*du[:,None];o=M_+v[:,None]*.88+vr;o*=np.interp(t,[0,.02,D-.9,D],[0,1,1,0])[:,None];o/=abs(o).max()/.95
wavfile.write(sys.argv[2],S,(o*32767).astype(np.int16));print('ses/muzik dB',20*np.log10(np.sqrt((v[e>.05]**2).mean())*.88/np.sqrt((M_[e>.05]**2).mean())))
