# Isin izlemeyle yildiz isiginda donmus deniz (yukseklik alani): kopuk buz levhalari, basinc sirtlari, kar.
import numpy as np,cv2,math,os
from numba import njit,prange
from scipy.spatial import cKDTree
from gezegen import W,H,V,F,stars,sm
N=4096;T=160.;PX=T/N
def pn(r,b,s=(1,1)):
    f=np.fft.fftfreq(N)*N;k=np.hypot(f[:,None]*s[0],f[None]*s[1]);k[0,0]=1;n=np.fft.ifft2(np.fft.fft2(r.normal(size=(N,N)).astype(F))*k**-b*(k>1.5)).real;return (n/n.std()).astype(F)
def bake():
    fn=V+'buz.npz'
    if os.path.exists(fn):return dict(np.load(fn))
    r=np.random.default_rng(7);yy,xx=np.mgrid[0:N,0:N].astype(F)*PX;w1,w2=pn(r,1.9),pn(r,1.9);Q=np.stack([(xx+w1*.9)%T,(yy+w2*.9)%T],-1).reshape(-1,2)
    n=70;c=r.random((n,2))*T;d,i=cKDTree(c,boxsize=T).query(Q,2,workers=2);e=(d[:,1]-d[:,0]).reshape(N,N).astype(F);a,b=np.sort(i,1).T;ed=(a*n+b)
    kind=r.random(n*n)[ed].reshape(N,N).astype(F);ph=r.random(n)[i[:,0]].reshape(N,N).astype(F);del d
    m=26000;c=r.random((m,2))*T;Q=np.stack([(xx+w2*.05)%T,(yy+w1*.05)%T],-1).reshape(-1,2);d,i=cKDTree(c,boxsize=T).query(Q,2,workers=2)
    dx=(Q-c[i[:,0]]+T/2)%T-T/2;tl=r.normal(0,.42,(m,2))[i[:,0]];blk=((r.random(m)**1.6)[i[:,0]]+(dx*tl).sum(1)).reshape(N,N).astype(F);crk=np.clip((d[:,1]-d[:,0]).reshape(N,N)/.10,0,1).astype(F);del d,dx,tl
    amp=np.clip(1+.55*pn(r,1.7),.1,2.2);ridge=np.exp(-(e/1.0)**2)*(kind>.42)*(.25+.95*np.clip(kind-.42,0,1)*1.6)*amp
    sas=pn(r,1.75,(1,.32));fine=pn(r,1.15);snow=.045*sas+.004*fine+.05*w1
    lead=np.clip(1-e/.55,0,1)*(kind<.16);lead=cv2.GaussianBlur(np.clip(lead*3,0,1),(0,0),1.8)
    h=ph*.10+snow;rb=np.maximum(0,blk*(.35+.65*crk))*ridge*1.25;rb=cv2.GaussianBlur(rb,(0,0),2.6);k=np.clip(rb*5-.25,0,1);h=h+np.maximum(rb,ridge*.45);h=h*(1-lead)-.10*lead
    h=h.astype(F);gyy,gxx=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*PX),(np.roll(h,-1,1)-np.roll(h,1,1))/(2*PX)
    nl=1/np.sqrt(1+gxx**2+gyy**2);nrm=np.dstack([-gxx*nl,nl,-gyy*nl])
    L=np.array([-.80,.30,.52]);L/=np.linalg.norm(L);sh=np.ones((N,N),F);s=2.
    while s<150:
        q=np.roll(h,(-int(round(s*L[2]/.95)),-int(round(s*L[0]/.95))),(0,1));sh=np.minimum(sh,np.clip(1-(q-h-s*PX*L[1]/.95)/(.02+s*PX*.035),0,1));s*=1.12;s+=.5
    sh=cv2.GaussianBlur(sh,(0,0),2.2);ao=np.ones((N,N),F)
    for sg,g in((5,1.8),(16,.9),(50,.35)):ao=ao*np.clip(1-g*np.clip(cv2.GaussianBlur(h,(0,0),sg)-h,0,1),.25,1)
    df=np.clip(nrm@L,0,1)*sh
    sn=np.dstack([np.full((N,N),.86),np.full((N,N),.90),np.full((N,N),.95)]);ic=np.dstack([np.full((N,N),.30),np.full((N,N),.55),np.full((N,N),.70)])
    bare=np.clip(k*(.35+.65*(1-np.clip(nrm[...,1],0,1)**3)),0,1)[...,None];al=sn*(1-bare)+ic*bare;al=al*(1-lead[...,None])+np.array([.018,.035,.05])*lead[...,None]
    C=al*(df[...,None]*np.array([.62,.80,1.12])*1.0+(ao*(.55+.45*nrm[...,1]))[...,None]*np.array([.10,.17,.33]))
    o=dict(h=h,c=C.astype(F),l=lead.astype(F));np.savez(fn,**o);return o
def mips(a,n=8):
    o=[a]
    for _ in range(n-1):o.append(cv2.resize(o[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return o
@njit(fastmath=True,inline='always')
def bi(a,x,z):
    n=a.shape[0];x=x%1.*n;z=z%1.*n;i=int(x);j=int(z);f=x-i;g=z-j;i%=n;j%=n;k=(i+1)%n;l=(j+1)%n
    return (a[j,i]*(1-f)+a[j,k]*f)*(1-g)+(a[l,i]*(1-f)+a[l,k]*f)*g
@njit(parallel=True,fastmath=True)
def march(h,cx,cy,cz,yaw,pit,foc):
    D=np.zeros((H,W),np.float32);X=np.zeros((H,W),np.float32);Z=np.zeros((H,W),np.float32)
    sy,cyw=math.sin(yaw),math.cos(yaw);sp,cp=math.sin(pit),math.cos(pit)
    for y in prange(H):
        for x in range(W):
            u=(x+.5-W/2)/foc;v=-(y+.5-H/2)/foc;q=1/math.sqrt(1+u*u+v*v);dy=(v*cp-sp)*q;f=(cp+v*sp)*q;dx=(u*q)*cyw+f*sy;dz=f*cyw-(u*q)*sy
            if dy>.002:continue
            t=max(.3,(cy-2.4)/max(1e-4,-dy)) if dy<0 else .3
            hit=False;pt=t
            for k in range(260):
                g=cy+dy*t-bi(h,(cx+dx*t)/160.,(cz+dz*t)/160.)
                if g<0.0006*t:
                    hit=True;break
                pt=t;t+=max(.012+.0016*t,g*.55)
                if t>900:break
            if hit:
                for k in range(6):
                    m=(pt+t)*.5
                    if cy+dy*m-bi(h,(cx+dx*m)/160.,(cz+dz*m)/160.)<0:t=m
                    else:pt=m
            if hit or dy<-.0015:D[y,x]=t;X[y,x]=cx+dx*t;Z[y,x]=cz+dz*t
    return D,X,Z
_b={}
def ice(t,i,cam,snow=0.,seed=0,starpos=(1450,560,1.7,20)):
    if not _b:
        b=bake();_b['h']=b['h'];_b['m']=mips(b['c']);_b['l']=mips(b['l'],5);r=np.random.default_rng(3);q=r.normal(size=(1024,1024)).astype(F);_b['q']=(cv2.GaussianBlur(q,(0,0),1.)*3+cv2.GaussianBlur(q,(0,0),5)*12)*.5;_b['g']=r.random((2048,2048)).astype(F)
    x0,y0,z0,yaw,pit,foc=cam;D,X,Z=march(_b['h'],x0,y0,z0,yaw,pit,foc)
    m=D>0;lod=np.clip(np.log2(np.maximum(D/foc*2.2/PX,1e-6)),0,6.99);C=np.zeros((H,W,3),F);bw=cv2.BORDER_WRAP
    for k in range(8):
        w=np.clip(1-np.abs(lod-k),0,1)*m
        if w.max()<=0:continue
        a=_b['m'][k];n=a.shape[0];ys=np.where(w.max(1)>0)[0];s=slice(ys[0],ys[-1]+1)
        C[s]+=w[s][...,None]*cv2.remap(a,((X[s]/T%1)*n-.5).astype(F),((Z[s]/T%1)*n-.5).astype(F),cv2.INTER_CUBIC if k==0 else cv2.INTER_LINEAR,borderMode=bw)
    dt=cv2.remap(_b['q'],(X/3.1%1*1024).astype(F),(Z/3.1%1*1024).astype(F),cv2.INTER_LINEAR,borderMode=bw);C*=(1+np.clip(1-D/26,0,1)*dt*.10*m)[...,None].clip(.6,1.5)
    gl=cv2.remap(_b['g'],(X/7%1*2048).astype(F),(Z/7%1*2048).astype(F),cv2.INTER_NEAREST,borderMode=bw);C+=((gl>.9988)*np.clip(1-D/22,0,1)*m*C[...,2]*3.0)[...,None]
    st=stars(*starpos,g=1.0);bl=cv2.GaussianBlur(cv2.resize(st,(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),9);sky=st*1.5+cv2.resize(bl,(W,H),interpolation=cv2.INTER_CUBIC)*4.2*np.array([.75,.85,1.15],F)
    hy=H/2-math.tan(pit)*foc;el=np.clip((hy-gy_)/foc,0,2);hz=np.array([.020,.040,.075],F);sky=sky*np.clip(el*9,0,1)[...,None]+hz*(np.exp(-el*5)[...,None]*1.0+.10)
    fg=(np.exp(-D/170.))[...,None];C=C*fg+hz*1.0*(1-fg);im=np.where(m[...,None],C,sky)
    e=cv2.GaussianBlur(m.astype(F),(0,0),.8)[...,None];im=np.where((e>.02)&(e<.98),im*.5+cv2.GaussianBlur(im,(0,0),.9)*.5,im)
    g=im.mean(2,keepdims=True);im=g+(im-g)*.72
    if snow>0:im=flakes(im,t,i,snow,seed)
    return im
gy_=np.arange(H,dtype=F)[:,None]*np.ones((1,W),F)
def flakes(im,t,i,a,seed):
    r=np.random.default_rng(50+seed);n=5200;z=1.1+16*r.random(n)**1.3;fo=1500
    x=((r.random(n)*1.6-.8)*z+(.35+.25*r.random(n))*t+.12*np.sin(t*1.3+r.random(n)*6))/z;x=(x+.8)%1.6-.8;yv=(r.random(n)*2.6+(.55+.3*r.random(n))*t/z*1.0)%2.6-1.3
    lay=np.zeros((H,W),F);big=np.zeros((H//2,W//2),F)
    for X,Y,Z_ in zip(x*fo+W/2,yv*fo*.75+H/2,z):
        s=.0045*fo/Z_
        if s>3.4:
            cv2.ellipse(big,(int(X*4),int(Y*4)),(int(s*1.5*8),int(s*1.5*8)),0,0,360,float(min(.2,.7/s)),-1,cv2.LINE_AA,3)
        else:cv2.ellipse(lay,(int(X*8),int(Y*8)),(max(5,int(s*8)),max(5,int(s*9))),0,0,360,float(min(1,.35+s*.25)),-1,cv2.LINE_AA,3)
    q=cv2.GaussianBlur(lay,(0,0),.8)+cv2.resize(cv2.GaussianBlur(big,(0,0),2.6),(W,H),interpolation=cv2.INTER_LINEAR)
    return im+(q*a)[...,None]*np.array([.24,.32,.44],F)
