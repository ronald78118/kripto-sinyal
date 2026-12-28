# 005 ozgun muzik (tamami hesapla): surekli yagmur ve gok gurultusu, re minor/frigyen kalin dronlar, buyuk davul, tek damla notalari, sozsuz ses; sonda majore donen isik. muzik.py ses.wav cikti.wav
import numpy as np,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
S=44100;D=46.0;N=int(D*S);t=np.arange(N)/S;r=np.random.default_rng(35);L=np.zeros((N,2));WET=np.zeros((N,2))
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
def damla(f,a,g,p=0): # suya dusen damla: asagidan yukari kayan kisa ses + yanki
    n=int(1.6*S);u=np.arange(n)/S;x=np.sin(2*np.pi*(f*u+f*.05*(1-np.exp(-u*40))))*np.exp(-u*5.5)*np.minimum(1,u/.004);put(L,x,a,g*.3,p);put(WET,x,a,g,-p)
def gurle(a,g,p=0): # gok gurultusu
    n=int(4.6*S);u=np.arange(n)/S;q=fl(np.abs(r.normal(size=n)),7)/.8;x=(fl(r.normal(size=n),[28,170],'band')*3.0+fl(r.normal(size=n),[150,900],'band')*np.exp(-u*3.2)*.8)*(np.exp(-u*.95)*np.minimum(1,u/.03))*(.5+.9*q*(.6+.4*np.sin(u*9+a)));put(L,x,a,g,p);put(WET,x,a,g*.6,-p)
for a,d,ch in((0,5.6,(D2/2,D2,A2,D3)),(4.7,5.4,(Bb1,F2,D3)),(9.4,7.2,(G2/2,D2,Bb2,A2*2)),(16.0,5.6,(D2/2,D2,Eb2*2,A2)),(20.9,4.8,(Bb1,F2,Bb2,D3)),(25.0,4.9,(C2/2,G2,C3,Eb2*2)),(29.1,7.6,(D2/2,A1,F2*2,A2*2)),(36.2,5.8,(D2/2,D2,A2,Fs*2,A2*2)),(41.3,4.7,(Bb1,D2,F2,C3*2))):
    for j,f in enumerate(ch):dron(f,a,min(d,D-a),.16,(-.35,.3,.1,-.15,.2)[j],1.3 if a in(0,16.,36.2) else .75)
d5,e5,f5,a5,c6=587.33,622.25,698.46,880.,1046.5
sesle([(d5,1.6),(e5,.5),(d5,1.8)],1.0,.16,.2)
sesle([(a5/2,1.4),(d5,.8),(e5,.7),(d5,1.6)],16.3,.18,-.2)
sesle([(f5,1.6),(e5,.6),(d5,1.4),(a5/2,2.0)],30.6,.17,.25)
sesle([(d5,.8),(739.99,1.2),(a5,2.6)],36.7,.27,0)
sesle([(f5,1.0),(d5,2.8)],41.9,.14,-.15)
for k in range(26):a=9.9+k*.235+r.random()*.12;damla((d5,f5,a5,a5*4/3,d5*2,a5/2)[r.integers(6)]*(1 if k%5 else .5),a,.055+.05*r.random(),r.uniform(-.7,.7))
for k in range(12):damla((d5,a5,f5)[k%3],29.6+k*.55,.05,.5*(-1)**k)
damla(293.66,12.7,.30);davul(12.72,.6,42)
for a,g in((0,1.),(5.0,.5),(9.6,.35),(16.2,.95),(18.6,.5),(21.2,.6),(23.2,.35),(25.3,.9),(29.4,.5),(33.0,.4),(36.4,1.15),(41.6,.8),(44.2,.4)):davul(a,g,38)
for a0,a1,g in((17.0,20.9,.30),(25.8,29.2,.44),(37.4,41.2,.34)):
    a=a0;k=0
    while a<a1:davul(a,g*(1 if k%4==0 else .5)*(.6+.4*(a-a0)/(a1-a0)),(50,66,58,72)[k%4],.35*(-1)**k);a+=(.66,.33,.33,.66)[k%4];k+=1
for a,g,p in((.12,.55,-.3),(1.85,.75,.2),(3.6,.5,-.4),(18.6,.4,.3),(22.6,.35,-.2),(26.4,.35,.3),(42.6,.28,.1)):gurle(a,g,p)
# yagmur yatagi (kesintisiz; uzayda susar, gok acilinca diner)
yg=np.interp(t,[0,4.9,5.1,9.5,9.8,16,16.4,21,21.4,29.3,29.8,35.6,38.6,41.4,41.9,46],[1.,1.,.04,.04,.62,.62,1.05,1.05,.8,.95,.85,.6,.05,.05,.8,.8])
for s_,p in((1,-.8),(2,.8)):
    q=np.random.default_rng(s_).normal(size=N);x=fl(q,[900,6500],'band')*.55+fl(q,[250,900],'band')*.5;x*=.85+.15*np.sin(2*np.pi*t/5.3+s_);put(L,x*yg,0,.095,p)
    k=np.zeros(N);i=np.random.default_rng(s_+9).integers(0,N-400,5200);k[i]=np.random.default_rng(s_+8).exponential(1,5200);put(L,fl(np.convolve(k,np.exp(-np.arange(300)/45)*np.sin(np.arange(300)*.42),'same'),2200,'high')*yg,0,.13,p)
rz=fl(np.random.default_rng(5).normal(size=N),[120,520],'band')*(.55+.45*np.sin(2*np.pi*t/4.1))**1.5*np.interp(t,[0,4.9,5.1,16,16.3,21,21.3,46],[.8,.8,0,.1,1.5,1.5,.5,.5]);put(L,rz,0,.20)
for c in(16.2,25.3,36.4):n=int(1.8*S);put(L,fl(r.normal(size=n),[200,2000],'band')*np.linspace(0,1,n)**3,c-1.8,.32)
sb=np.sin(2*np.pi*D2*.5*t+1.2*np.sin(2*np.pi*.09*t))+.5*np.sin(2*np.pi*D2*1.*t);sb=np.tanh(sb*1.4)*(.65+.35*np.sin(2*np.pi*t*.17))*np.interp(t,[0,5,9,16,21,29,36,41,46],[1,.7,.4,1.1,.7,.7,1.2,.8,.7]);put(L,fl(sb,230),0,.11)
n=int(5*S);ir=r.normal(size=(n,2))*np.exp(-np.arange(n)/S*1.35)[:,None];ir=np.stack([fl(ir[:,k],3800) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
L+=np.stack([fftconvolve(WET[:,k],ir[:,k])[:N] for k in(0,1)],1)*.62
s,v=wavfile.read(sys.argv[1]);v=(v if v.ndim==1 else v[:,0]).astype(float)/32768;v=np.interp(t,np.arange(len(v))/s,v,right=0);v=fl(v,65,'high');v=v+.35*fl(v,170);e=np.sqrt(fl(v**2,8).clip(0));v=v/(1+np.maximum(0,e/.10-1)*.45);v/=abs(v).max()
vr=np.stack([fftconvolve(np.r_[np.zeros(int(.03*S)),v][:N],ir[:,k]*np.exp(-np.arange(n)/S*1.2))[:N] for k in(0,1)],1)*.075
e=np.sqrt(fl(v**2,3.5).clip(0));du=sosfiltfilt(butter(1,2.5,fs=S,output='sos'),1-.64*np.clip(e/.07,0,1))
L/=np.percentile(abs(L),99.9);M_=np.tanh(L*.8)*.70*du[:,None];o=M_+v[:,None]*.88+vr;o*=np.interp(t,[0,.02,D-.9,D],[0,1,1,0])[:,None];o/=abs(o).max()/.95
wavfile.write(sys.argv[2],S,(o*32767).astype(np.int16));print('ses/muzik dB',20*np.log10(np.sqrt((v[e>.05]**2).mean())*.88/np.sqrt((M_[e>.05]**2).mean())))
