# 004 ozgun muzik (tamami hesapla): cam gibi parlak ust sesler, kalin dron, seyrek buyuk davul, saat vurusu (golge), kis ruzgari, goktasi ugultusu. muzik.py ses.wav cikti.wav
import numpy as np,sys
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
S=44100;D=46.0;N=int(D*S);t=np.arange(N)/S;r=np.random.default_rng(14);L=np.zeros((N,2));WET=np.zeros((N,2))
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
for a,d,ch in((0,5.4,(A1,E2,A1*4,C2*4)),(4.5,5.2,(F2/1,C2*2,A1*4,E2*4)),(9.0,4.8,(E2,B1*2,E2*4)),(13.1,5.0,(D2,A1*2,Fs*2,D2*4)),(17.5,4.9,(A1,E2,C2*4)),(21.7,6.4,(A1,E2,B1*4)),(27.2,6.0,(F2/2,F2,C2*2,E2*2)),(32.5,4.4,(D2/2,D2,A1*2)),(36.0,5.6,(D2/2,A1,D2*2,Fs*4,A1*4)),(40.8,5.2,(A1,E2,A1*2,B1*4,E2*4))):
    for j,f in enumerate(ch):dron(f,a,min(d,D-a),.15,(-.35,.3,.1,-.15,.2)[j],1.25 if a in(0,13.1,36.) else .8)
a4=A1*8;e4=E2*4;b4=B1*8;c5=C2*8;d5=D2*8;e5=E2*8;fs5=Fs*4
sesle([(e5,1.4),(d5,.4),(c5,.6),(b4,1.6)],.9,.17,.2)
sesle([(a4,1.0),(b4,.5),(d5,1.0),(fs5,1.6)],13.5,.20,-.2)
sesle([(e5,1.2),(c5,.6),(b4,.5),(a4,1.9)],17.9,.15,.25)
sesle([(a4,.9),(d5,.9),(fs5,1.4),(e5,1.8)],36.0,.24,0)
sesle([(c5,.8),(b4,.8),(a4,2.6)],41.5,.16,-.15)
for a,f,p in((.05,A1*16,-.4),(4.7,C2*16,.4),(5.9,E2*16,-.5),(7.2,B1*16,.5),(9.1,E2*16,0),(10.6,B1*16,-.4),(12.0,G2*8,.4),(27.6,E2*16,.3),(29.4,C2*16,-.3),(31.0,B1*16,.3),(41.0,A1*16,0),(42.7,E2*16,.4),(44.2,B1*16,-.4)):cam(f,a,.075,p)
for k in range(12):cam((A1*8 if k%2 else E2*8),21.95+k*.47,.055,.45*(-1)**k,1.3) # saat
for a,g in((0,.85),(4.7,.45),(9.1,.35),(13.3,.85),(17.7,.55),(21.9,.5),(27.5,.6),(32.7,.45),(36.1,1.),(41.0,.75)):davul(a,g,40)
for a0,a1,g in((13.9,17.4,.26),(36.7,40.8,.42)):
    a=a0;k=0
    while a<a1:davul(a,g*(1 if k%3==0 else .55)*(.65+.35*(a-a0)/(a1-a0)),(52,64,70)[k%3],.3*(-1)**k);a+=(.7,.35,.35)[k%3];k+=1
def ruz(s,f0,f1):return fl(np.random.default_rng(s).normal(size=N),[f0,f1],'band')*(.55+.45*np.sin(2*np.pi*t/(3.7+s)+s))**1.6
g=np.interp(t,[0,4.5,4.8,9.0,9.4,13.2,17.6,21.9,27.4,28.4,32.4,33,40.9,41.5,46],[.7,.7,.0,.0,.35,.9,.5,.25,.5,1.8,1.9,.7,.8,.8,.6])
for s,p in((1,-.5),(2,.5),(3,0)):put(L,(ruz(s,260,640)+.5*ruz(s+5,900,2600))*g,0,.13,p)
dz=ruz(9,120,900)*(.5+.5*np.sin(2*np.pi*t/6.1))**2*np.interp(t,[0,4.5,4.8,9,9.2,13,13.3,46],[1.6,1.6,0,0,.9,.9,0,0]);put(L,dz,0,.25) # deniz
for a,g_,p in((34.8,.6,-.5),(37.9,.85,.4),(36.4,.35,.2),(39.4,.4,-.3)): # goktasi gecisi
    n=int(3.0*S);u=np.arange(n)/S;x=fl(r.normal(size=n),[50,420],'band')*np.exp(-((u-.9)/.55)**2)*2+fl(r.normal(size=n),[900,3800],'band')*np.exp(-((u-.8)/.35)**2)*.35;put(L,x,a-.4,g_*.42,p);put(WET,x,a-.4,g_*.3,-p)
for c in(13.3,36.1,41.0):n=int(1.7*S);put(L,fl(r.normal(size=n),[200,2000],'band')*np.linspace(0,1,n)**3,c-1.7,.30)
sb=np.sin(2*np.pi*A1*.5*2*t+1.2*np.sin(2*np.pi*.09*t))+.5*np.sin(2*np.pi*A1*1.5*t);sb=np.tanh(sb*1.3)*(.65+.35*np.sin(2*np.pi*t*.19))*np.interp(t,[0,9,13,27,32,36,41,46],[.8,.4,.9,.6,.6,1.2,.9,.7]);put(L,fl(sb,230),0,.10)
n=int(5*S);ir=r.normal(size=(n,2))*np.exp(-np.arange(n)/S*1.35)[:,None];ir=np.stack([fl(ir[:,k],3800) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
L+=np.stack([fftconvolve(WET[:,k],ir[:,k])[:N] for k in(0,1)],1)*.62
s,v=wavfile.read(sys.argv[1]);v=(v if v.ndim==1 else v[:,0]).astype(float)/32768;v=np.interp(t,np.arange(len(v))/s,v,right=0);v=fl(v,65,'high');v=v+.35*fl(v,170);e=np.sqrt(fl(v**2,8).clip(0));v=v/(1+np.maximum(0,e/.10-1)*.45);v/=abs(v).max()
vr=np.stack([fftconvolve(np.r_[np.zeros(int(.03*S)),v][:N],ir[:,k]*np.exp(-np.arange(n)/S*1.2))[:N] for k in(0,1)],1)*.075
e=np.sqrt(fl(v**2,3.5).clip(0));du=sosfiltfilt(butter(1,2.5,fs=S,output='sos'),1-.64*np.clip(e/.07,0,1))
L/=np.percentile(abs(L),99.9);M_=np.tanh(L*.8)*.70*du[:,None];o=M_+v[:,None]*.88+vr;o*=np.interp(t,[0,.02,D-.9,D],[0,1,1,0])[:,None];o/=abs(o).max()/.95
wavfile.write(sys.argv[2],S,(o*32767).astype(np.int16));print('ses/muzik dB',20*np.log10(np.sqrt((v[e>.05]**2).mean())*.88/np.sqrt((M_[e>.05]**2).mean())))
