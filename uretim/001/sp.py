import numpy as np,cv2,math
W,H=1080,1920
P='/home/claude/g/n3d/Images and Textures/'
def sm(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
E=cv2.imread('earth.png')[...,::-1].astype(np.float32)
E=np.clip((E-14)*1.08,0,255)
M=np.fromfile('moon.raw',np.uint8).reshape(1600,1600,4)[...,:3].astype(np.float32);M=255*(M/255)**1.5
ST=np.fromfile('star.raw',np.uint8).reshape(H,W);STAR=(ST[...,None]*np.array([.62,.64,.7])).astype(np.uint8)
rng=np.random.default_rng(5)
def disk(n):
    y,x=np.mgrid[0:n,0:n];return np.clip(n/2-1-np.hypot(x-n/2+.5,y-n/2+.5),0,1).astype(np.float32)
def put(im,s,a,x,y,k=1.):
    h,w=a.shape;x=int(round(x));y=int(round(y));x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    A=(a[y0-y:y1-y,x0-x:x1-x]*k)[...,None];im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-A)+s[y0-y:y1-y,x0-x:x1-x]*A
def grain(im,i):
    r=np.random.default_rng(i);g=cv2.resize(r.normal(0,3.2,(H//2,W//2)).astype(np.float32),(W,H));return np.clip(im+g[...,None],0,255).astype(np.uint8)
VG=(1-.3*(((np.arange(W)-540)/760)**2+((np.arange(H)[:,None]-960)/1350)**2))[...,None].astype(np.float32)
# 1) foto kaydirma
def photo(name,gain=1,off=0):
    p=cv2.imread(P+name)[...,::-1].astype(np.float32);return np.clip((p-off)*gain,0,255)
def pan(p,cx,cy,w,rot,i,shake=0,vig=1):
    s=W/w;A=cv2.getRotationMatrix2D((cx,cy),rot,s);A[0,2]+=W/2-cx+shake*math.sin(i*2.1);A[1,2]+=H/2-cy+shake*math.cos(i*1.7)
    return grain(cv2.warpAffine(p,A,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)*VG,i)
# 2) parcalanma
MD=300;ms=cv2.resize(M,(MD,MD),interpolation=cv2.INTER_AREA);ma=disk(MD)
from scipy.spatial import cKDTree
def cells(p,n):
    q=rng.random((n,2))*MD;return cKDTree(q).query(p+cv_w(p))[1]
wob=cv2.GaussianBlur(rng.normal(size=(MD,MD,2)).astype(np.float32),(0,0),2.5);wob*=2.6/wob.std()
def cv_w(p):
    i=np.clip(p.astype(int),0,MD-1);return wob[i[:,1],i[:,0]]
NP=700000;p0=rng.random((int(NP*1.28),2))*MD;p0=p0[np.hypot(*(p0-MD/2).T)<MD/2-1][:NP];NP=len(p0)
pc=ms[np.clip(p0[:,1].astype(int),0,MD-1),np.clip(p0[:,0].astype(int),0,MD-1)]
c1=cells(p0,60);c2=cells(p0,900);c3=cells(p0,9000)
def V(c,n):return rng.normal(0,1,(n,2))[c]
v1,v2,v3,v4=V(c1,60),V(c2,900),V(c3,9000),rng.normal(0,1,(NP,2));dust=(rng.random(9000)[c3]<.45)*(rng.random(NP)**.5);tone=(.72+.5*rng.random(9000))[c3]
x0,y0_=p0[:,0]-MD/2,p0[:,1]-MD/2;rad=np.hypot(x0,y0_)/(MD/2)
ES=cv2.resize(E,(1060,1060),interpolation=cv2.INTER_AREA);EA=disk(1060)
def brk(s,i):
    im=(STAR*VG).astype(np.float32);put(im,ES,EA,250-530-6*s,1230-530-4*s)
    e=max(0,s-.55);j=3*sm(0,.6,s);cx=700+3*s+j*math.sin(i*2.3);cy=560+j*math.cos(i*1.9)
    d=np.array([-.62,.78]);p=np.array([.78,.62]);g=e*(.35+.65*rad)*(.6+.4*e)
    a0=x0*d[0]+y0_*d[1];b0=x0*p[0]+y0_*p[1]
    st=a0*(1+.62*e+.42*e*e)+g*(16*v1[:,0]+15*v2[:,0]+9*v3[:,0]+34*dust*v4[:,0]);la=b0*(1-.05*e)+g*(7*v1[:,1]+8*v2[:,1]+6*v3[:,1]+20*dust*v4[:,1])
    la=la-(st*st-a0*a0)/2300
    X=(cx+st*d[0]+la*p[0]);Y=(cy+st*d[1]+la*p[1]);o=(X>=0)&(X<W-1)&(Y>=0)&(Y<H-1);ix=Y[o].astype(np.int32)*W+X[o].astype(np.int32)
    n=np.bincount(ix,None,W*H).reshape(H,W).astype(np.float32);k=(1+(tone-1)*sm(0,1,e))[o]
    C=np.dstack([np.bincount(ix,pc[o,q]*k,W*H).reshape(H,W) for q in range(3)]).astype(np.float32)
    n=cv2.GaussianBlur(n,(0,0),.75);C=cv2.GaussianBlur(C,(0,0),.75);al=(1-np.exp(-n*.55))[...,None];im=im*(1-al)+C/np.maximum(n,1e-3)[...,None]*al
    h=cv2.GaussianBlur(cv2.resize(n,(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),5);h=cv2.resize(h,(W,H));hz=(sm(0,1.3,e)*.30*(1-np.exp(-h*.8)))[...,None];im=im+(255-im)*hz*np.array([.74,.70,.63],np.float32)
    return grain(im,i)
# 3) halka
NR=512;rr=np.linspace(0,1,NR);g1=lambda sg:cv2.GaussianBlur(np.repeat(rng.random((NR,1)).astype(np.float32),3,1),(0,0),sg)[:,1];n1=lambda v:(v-v.mean())/v.std();prof=np.clip(.52+.30*n1(g1(14))+.13*n1(g1(1.6)),.04,1)
prof=prof*np.clip(rr/.06,0,1)*np.clip((1-rr)/.12,0,1);prof[int(.62*NR):int(.655*NR)]*=.12
nz=cv2.GaussianBlur(rng.normal(size=(NR,4096)).astype(np.float32),(0,0),9,sigmaY=.8);nz/=nz.std();fine=cv2.GaussianBlur(rng.normal(size=(NR,4096)).astype(np.float32),(0,0),.8);fine/=fine.std()
TX=(prof[:,None]*np.clip(1+.22*nz+.28*fine,.1,2.2)).astype(np.float32)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def ring(s,i,z0=1.,fill=None):
    R=205*z0*(1+.018*s);cx,cy=540,790;tl=.27+.012*s;rot=-.30
    im=(STAR*VG).astype(np.float32)
    x=(gx-cx)*math.cos(rot)+(gy-cy)*math.sin(rot);y=(-(gx-cx)*math.sin(rot)+(gy-cy)*math.cos(rot))
    Y=y/tl;r=np.sqrt(x*x+Y*Y)/R;th=np.arctan2(Y,x)
    mp=((th/6.28318+.5+.012*s*(2.2/np.clip(r,1,9))**1.5)%1*4095).astype(np.float32);mr=((r-1.55)/(2.62-1.55)*(NR-1)).astype(np.float32)
    d=cv2.remap(TX,mp,mr,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    f=1 if fill is None else fill
    if f<1:
        a=(th+2.2)%6.28318;d=d*np.clip((f*7.6-a)/1.1+.0,0,1)
    # Dunya golgesi: isik sol-alttan
    L=np.array([-.93,.18]);al=x*L[0]+Y*L[1]*.9;pe=np.abs(-x*L[1]+Y*L[0]*1.0);sh=1-np.clip((-al)/(R*.05),0,1)*np.clip((R*1.0-pe)/(R*.10),0,1)*.93;d=d*sh
    A=np.clip(d*1.25,0,.93)[...,None];C=np.array([214,200,178],np.float32)*(.72+.35*np.clip(d,0,1))[...,None]
    back=(Y<0)[...,None]
    im=np.where(back,im*(1-A)+C*A,im);n=int(2*R);es=cv2.resize(E,(n,n),interpolation=cv2.INTER_AREA);put(im,es,disk(n),cx-n/2,cy-n/2);im=np.where(back,im,im*(1-A)+C*A)
    return grain(im,i)
if __name__=='__main__':
    T=photo('Moon - Lunar Terrain/Moon - Lunar Terrain.jpg',1.05,25);F=photo('Moon - Lunar Far Side/Moon - Lunar Far Side.jpg')
    a=[pan(T,2050,1400,1500,0,1),pan(F,1500,1500,1300,8,2),brk(.5,3),brk(1.3,4),brk(2.2,4),brk(3.5,5),ring(.8,6,fill=.5),ring(4,7)]
    cv2.imwrite('p.jpg',np.hstack([cv2.resize(x,(420,747),interpolation=3) for x in a])[...,::-1])
