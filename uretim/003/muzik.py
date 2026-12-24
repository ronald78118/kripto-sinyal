# 003 ozgun muzik (tamami hesapla): kalin soluk dronlar, sozsuz tek ses, buyuk davullar, ruzgar, derin yanki. muzik.py ses.wav cikti.wav
import numpy as np,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
S=44100;D=59.8;N=int(D*S);t=np.arange(N)/S;r=np.random.default_rng(3);L=np.zeros((N,2));WET=np.zeros((N,2))
def fl(x,f,b='low',o=2):return sosfilt(butter(o,f,b,fs=S,output='sos'),x)
def put(B,x,a,g=1,p=0):
    i=int(a*S);x=x[:max(0,N-i)];B[i:i+len(x),0]+=x*g*(1-p)**.5;B[i:i+len(x),1]+=x*g*(1+p)**.5
def env(n,a,b):u=np.arange(n)/S;return np.minimum(1,np.minimum(u/a,(n/S-u)/b)).clip(0)
def horn(f,a,d,g,p=0,br=1.):  # kalin bakir dron: yavas acilan filtre
    n=int(d*S);u=np.arange(n)/S;x=np.zeros(n)
    for q in(-.0045,.0,.0038):
        ph=2*np.pi*f*(1+q)*u+r.random()*6
        for k in range(1,15):x+=np.sin(k*ph)/k**.95
    lo=fl(x,f*2.2);hi=fl(x,min(2600,f*12));o=np.sin(np.pi*np.clip(u/d,0,1))**2*br;y=np.tanh((lo*(1-o)+hi*o)*.35)*env(n,1.1,1.3);put(L,y,a,g*.6,p);put(WET,y,a,g*.5,-p)
def voice(ns,a,g,p=0):  # sozsuz agit: (nota, sure) kaydirmali, ah formantlari
    d=sum(x[1] for x in ns);n=int(d*S);u=np.arange(n)/S;f=np.zeros(n);c=0
    for h,q in ns:f[int(c*S):int((c+q)*S)]=h;c+=q
    f[f==0]=ns[-1][0];f=sosfiltfilt(butter(1,5,fs=S,output='sos'),f,padtype='constant');vb=np.sin(2*np.pi*5.3*u)*.012*np.clip((u%1.6)/.9,0,1);ph=2*np.pi*np.cumsum(f*(1+vb+.002*fl(r.normal(size=n),9)*8))/S
    x=sum(np.sin(k*ph)/k**1.1 for k in range(1,24))+r.normal(size=n)*.10
    y=sum(fl(x,[c_-w/2,c_+w/2],'band',1)*q for c_,w,q in((760,110,1.),(1180,130,.65),(2750,220,.22),(3500,260,.12)))+fl(x,420)*.18;y*=env(n,.35,.9);y/=abs(y).max();put(L,y,a,g*.4,p);put(WET,y,a,g*1.0,-p)
def drum(a,g,f=48,p=0):
    n=int(2.6*S);u=np.arange(n)/S;x=np.sin(2*np.pi*(f*u+5.5*(1-np.exp(-u*16))))*np.exp(-u*2.6)+fl(r.normal(size=n),[90,700],'band')*np.exp(-u*17)*1.1+fl(r.normal(size=n),3000)*np.exp(-u*60)*.25;put(L,x,a,g,p);put(WET,x,a,g*.35,-p)
C,Cs,Ds,Fn,Gn,Ab,Bb=32.70,34.65,38.89,43.65,49.0,51.91,58.27
for a,d,ch in((0,5.6,(C*2,Gn*2,C)),(5.0,5.4,(C*2,Ds*4,Gn*2)),(9.9,4.2,(Ab,Ds*4,C*4)),(13.4,5.6,(C*2,Cs*4,Gn*2)),(18.5,3.4,(Ab*1,C*4,Ds*4)),(21.4,4.2,(C*2,Gn*2)),(25.0,6.8,(C*2,Cs*4,Gn*2,C)),(31.2,6.6,(C,C*2,Gn*2)),(37.1,8.4,(C,C*2,Cs*4,Gn*2)),(45.,4.2,(Ab,Ds*4,Ab*4)),(48.6,7.3,(C*2,Gn*2,Ds*4,C*4)),(55.3,4.5,(C*2,Gn*2,C*4))):
    for j,f in enumerate(ch):horn(f,a,min(d,D-a),.13 if a not in(25.0,37.1,48.6) else .17,(-.4,.35,.1,-.15)[j],1.2 if a in(0,13.4,25.0,37.1,48.6) else .7)
n4,ds4,cs4,g4,ab4,f4,c5,bb4=C*8,Ds*8,Cs*8,Gn*8,Ab*8,Fn*8,C*16,Bb*8
voice([(g4,.9),(ab4,.35),(g4,1.1),(f4,.3),(ds4,.4),(cs4,.5),(n4,1.0)],1.2,.20,.2)
voice([(c5,1.0),(bb4,.3),(ab4,.3),(g4,1.5)],10.3,.15,-.3)
voice([(ds4,.8),(f4,.25),(ds4,.25),(cs4,.6),(n4,1.4)],21.6,.17,.25)
voice([(g4,1.),(ab4,.3),(c5,1.6),(cs4*2,.4),(c5,.5),(ab4,.4),(g4,1.9)],48.8,.26,0)
voice([(ds4,.7),(cs4,.6),(n4,2.)],56.0,.15,.2)
for a,ns in((37.4,((C*2,2.2),(Cs*2,.8),(C*2,2.6))),(33.0,((C*2,1.6),(Gn,1.8)))):  # kalin koro, bogaz sesi
    for q in(-.006,0,.007):voice([(h*2*(1+q),d_) for h,d_ in ns],a+abs(q)*8,.13,q*70);voice([(h*(1+q),d_) for h,d_ in ns],a+abs(q)*8,.10,-q*70)
for a in(0,5.2,10.05,13.5,18.6,21.45,25.1,31.3,37.3,45.1,48.7,55.4):drum(a,.80 if a in(0,13.5,25.1,37.3,48.7) else .42,42)
for a0,a1,g in((14.3,18.5,.30),(25.9,31.2,.42),(38.1,44.8,.30),(49.5,55.2,.34)):
    a=a0;k=0
    while a<a1:drum(a,g*(1 if k%4 in(0,3) else .55)*(.6+.4*(a-a0)/(a1-a0)),(50,66,62,52)[k%4],.3*(-1)**k);a+=(.8,.4,.4,.8)[k%4]*(.92 if a0==25.9 else 1);k+=1
w=lambda s,f0,f1:fl(np.random.default_rng(s).normal(size=N),[f0,f1],'band')*(.55+.45*np.sin(2*np.pi*t/(4.1+s)+s))**1.6
g=np.interp(t,[0,5.1,5.4,9.9,10.2,18.6,21.4,25.1,27,30.5,32.0,35,37.3,45,45.4,48.5,48.9,55.4,59.8],[.5,.5,.08,.08,.8,.7,.45,.6,1.5,2.4,1.9,.8,.5,.5,.08,.08,.5,.6,.5])
for s,p in((1,-.5),(2,.5),(3,0)):put(L,(w(s,250,620)+.55*w(s+5,900,2400))*g,0,.17,p)
put(L,fl(r.normal(size=N),130)*np.interp(t,[0,25,28,30.8,33.5,59.8],[0,0,.5,1,0,0]),0,.8)
for c in(13.5,25.1,37.3,48.7):n=int(1.8*S);put(L,fl(r.normal(size=n),[200,1800],'band')*np.linspace(0,1,n)**3,c-1.8,.35)
sb=np.sin(2*np.pi*C*t+1.5*np.sin(2*np.pi*.11*t))+.45*np.sin(4*np.pi*C*t)+.22*np.sin(6*np.pi*C*t);sb=np.tanh(sb*1.4)*(.6+.4*np.sin(2*np.pi*t*.23))*np.interp(t,[0,10,13,31,33,45,46,49,59.8],[.6,.35,.8,.9,1.2,1.2,.4,1,.7]);put(L,fl(sb,240),0,.13)  # ugultulu alt bas
n=int(4.6*S);ir=r.normal(size=(n,2))*np.exp(-np.arange(n)/S*1.5)[:,None];ir=np.stack([fl(ir[:,k],3200) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
L+=np.stack([fftconvolve(WET[:,k],ir[:,k])[:N] for k in(0,1)],1)*.6
s,v=wavfile.read(sys.argv[1]);v=(v if v.ndim==1 else v[:,0]).astype(float)/32768;v=np.interp(t,np.arange(len(v))/s,v,right=0);v=fl(v,65,'high');v=v+.35*fl(v,170);e=np.sqrt(fl(v**2,8).clip(0));v=v/(1+np.maximum(0,e/.10-1)*.45);v/=abs(v).max()
vr=np.stack([fftconvolve(np.r_[np.zeros(int(.03*S)),v][:N],ir[:,k]*np.exp(-np.arange(n)/S*1.2))[:N] for k in(0,1)],1)*.075
e=np.sqrt(fl(v**2,3.5).clip(0));du=sosfiltfilt(butter(1,2.5,fs=S,output='sos'),1-.62*np.clip(e/.07,0,1))
L/=np.percentile(abs(L),99.9);o=np.tanh(L*.8)*.74*du[:,None]+v[:,None]*.85+vr;o*=np.interp(t,[0,.02,D-.9,D],[0,1,1,0])[:,None];o/=abs(o).max()/.95
wavfile.write(sys.argv[2],S,(o*32767).astype(np.int16));print('ses/muzik rms orani dB',20*np.log10(np.sqrt((v[e>.05]**2).mean())*.85/np.sqrt(((np.tanh(L*.8)*.6*du[:,None])[e>.05]**2).mean())))
