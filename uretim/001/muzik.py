import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
S=44100;N=40*S;t=np.arange(N)/S;r=np.random.default_rng(1);L=np.zeros((N,2))
def lp(x,f,b='low'):return sosfilt(butter(2,f,b,fs=S,output='sos'),x)
def put(x,a,g=1,p=0):
    i=int(a*S);x=x[:N-i];L[i:i+len(x),0]+=x*g*(1-p)**.5;L[i:i+len(x),1]+=x*g*(1+p)**.5
def pad(fs,a,b,g):
    n=int((b-a)*S);u=np.arange(n)/S;x=sum(np.sin(2*np.pi*f*d*u+k)/(1+i*.4) for i,f in enumerate(fs) for k,d in((0,1),(1,1.004),(2,.996)))
    put(x*np.minimum(1,np.minimum(u/1.2,(b-a-u)/1.2)),a,g)
A,C,D,E,F,G=110,130.81,146.83,164.81,174.61,196
for a,b,ch in((0,8.2,(A,C*2,E*2)),(7.2,13.4,(F/2,A*2,C*2)),(12.4,18.8,(D/2,A*2,F*2)),(17.8,27.6,(E/2,G*2,E*2)),(28.4,34.6,(F/2,A*2,C*4,E*2)),(33.6,40,(C/2,G*2,E*4,C*4))):pad(ch,a,b,.045)
sea=lp(r.normal(size=N),650)*(.6+.4*np.sin(2*np.pi*t/5.3))*np.interp(t,[0,2.5,3.5,8,18,24,27,27.8,40],[.8,.8,.25,.3,.7,1,1,0,0]);put(sea,0,.22)
def boom(a,g,f=48):
    u=np.arange(3*S)/S;put((np.sin(2*np.pi*(f*u+10*(1-np.exp(-u*9))))*np.exp(-u*1.8)+lp(r.normal(size=len(u)),220)*np.exp(-u*3)*1.4),a,g)
def whoosh(a,d,g):
    n=int(d*S);u=np.linspace(0,1,n);put(lp(r.normal(size=n),[400,2600],'band')*np.sin(np.pi*u**1.6)**2,a,g)
boom(0,.55);whoosh(2.4,1.1,.5)
for a in(7,12,17,22.4):whoosh(a,1.6,.28);boom(a+1.2,.4)
T=3.6;step=1.0
while T<27.2:
    u=np.arange(int(.3*S))/S;put(np.sin(2*np.pi*(46*u+3*(1-np.exp(-u*30))))*np.exp(-u*9),T,.30)
    put(lp(r.normal(size=len(u)),6000,'high')*np.exp(-u*70),T+step/2,.012);step=np.interp(T,[3,12,17,22,27],[1,.75,.6,.5,.33]);T+=step
boom(27.95,1.0,38)
n=int(3*S);put(lp(r.normal(size=n),1200)*np.exp(-np.linspace(0,5,n)),28.4,.35)
seq=[A*8,C*8,E*8,G*8,E*8,C*8]
for i,a in enumerate(np.arange(30,38.6,.36)):
    u=np.arange(int(1.4*S))/S;f=seq[i%6]/2;put((np.sin(2*np.pi*f*u)+.3*np.sin(4*np.pi*f*u))*np.exp(-u*3.6),a,.085,.5*(-1)**i)
L=np.tanh(L*1.25);L*=np.interp(t,[0,.01,38.8,40],[0,1,1,.0])[:,None];L*=.89/abs(L).max()
wavfile.write('a.wav',S,(L*32767).astype(np.int16))
