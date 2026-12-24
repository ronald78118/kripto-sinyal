# Gercek uydu/uzay araci haritalarini kureye isik fizigiyle giydirir; Gunes yuzeyi hesapla uretilir.
import numpy as np,cv2,math,os
W,H=1080,1920
V=os.environ.get('VERI','/home/claude/w/v/');P=os.environ.get('NASA','/home/claude/w/nasa/r/Images and Textures/')
F=np.float32
def sm(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def rd(p,g=1):
    a=cv2.imread(p,g)
    if a is None:raise SystemExit('yok: '+p)
    return a[...,::-1] if a.ndim==3 else a
def lin(a):return (a.astype(F)/255)**2.2
def pad(a):return np.concatenate([a,a[:,:2]],1)
gx,gy=np.meshgrid(np.arange(W,dtype=F),np.arange(H,dtype=F))
def tone(c,i,g=3.0,ex=1.):
    c=np.clip(c*ex,0,None);c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);c=255*np.clip(c,0,1)**(1/2.2)
    r=np.random.default_rng(i);n=cv2.resize(r.normal(0,g,(H*2//3,W*2//3)).astype(F),(W,H));return np.clip(c+n[...,None],0,255).astype(np.uint8)
def geo(cx,cy,R,lat,lon,rot=0):
    x=(gx-cx)/R;y=-(gy-cy)/R;r2=x*x+y*y;z=np.sqrt(np.clip(1-r2,0,1));a=math.radians(rot);x,y=x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)
    p=math.radians(lat);Y=y*math.cos(p)+z*math.sin(p);Z=z*math.cos(p)-y*math.sin(p)
    la=np.arcsin(np.clip(Y,-1,1));lo=np.arctan2(x,Z)+math.radians(lon)
    return x,y,z,np.sqrt(r2),(lo/(2*np.pi)+.5)%1,.5-la/np.pi
def samp(t,u,v):
    h,w=t.shape[:2];w-=2;return cv2.remap(t,(u*w).astype(F),np.clip(v*h-.5,0,h-1).astype(F),cv2.INTER_LINEAR)
def nrm(v):v=np.array(v,float);return v/np.linalg.norm(v)
_s=None
def stars(cx=1500,cy=600,s=1.35,rot=0,g=1.):
    global _s
    if _s is None:a=rd(P+'Tycho Star Map/Tycho Star Map.jpg').astype(F);_s=np.clip(a-np.percentile(a,90),0,255)/255
    A=cv2.getRotationMatrix2D((cx,cy),rot,s);A[0,2]+=W/2-cx;A[1,2]+=H/2-cy
    return cv2.warpAffine(_s,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP).clip(0,1)**1.6*g
_e={}
def earth(cx,cy,R,lat,lon,sun,day=1.,night=1.,frost=0.,amb=0.,drift=0.,st=None):
    if not _e:
        _e['d']=pad(lin(rd(V+'renk.jpg')));_e['c']=pad(rd(V+'clouds.jpg',0).astype(F)/255);n=pad(rd(V+'night.jpg',0).astype(F)/255);_e['n']=n;_e['ng']=cv2.GaussianBlur(n,(0,0),3.5)
        _e['w']=pad(rd(V+'spec.jpg',0).astype(F)/255);t=pad(cv2.GaussianBlur(cv2.resize(rd(V+'topo.png',0),(4096,2048),interpolation=cv2.INTER_CUBIC).astype(F),(0,0),.8));_e['tx']=cv2.Sobel(t,5,1,0,scale=1/8);_e['ty']=cv2.Sobel(t,5,0,1,scale=1/8);_e['t']=t/255
        r=np.random.default_rng(2);a=sum(cv2.resize(r.normal(size=(8*2**k,16*2**k)).astype(F),(4096,2048),interpolation=cv2.INTER_CUBIC)*.62**k for k in range(7));a=a/a.std()*np.clip(np.sin(np.linspace(0,np.pi,2048))*2.6-.3,0,1)[:,None].astype(F);_e['f']=pad(a);q=rd(P+'Jupiter - Europa/Jupiter - Europa.jpg').astype(F).mean(2);q=cv2.resize(q,(4096,2048),interpolation=cv2.INTER_CUBIC);_e['k']=pad(np.clip((cv2.GaussianBlur(q,(0,0),25)-q)/90,0,1))
    x,y,z,r,u,v=geo(cx,cy,R,lat,lon);S=nrm(sun);ins=np.clip((1-r)*R+.5,0,1)[...,None]
    D=samp(_e['d'],u,v);w=samp(_e['w'],u,v);C=samp(_e['c'],(u+drift)%1,v);Cs=samp(_e['c'],(u+drift-S[0]*.0016)%1,np.clip(v+S[1]*.0016,0,1))
    L=np.clip(x*S[0]+y*S[1]+z*S[2],-1,1);bump=-(samp(_e['tx'],u,v)*S[0]-samp(_e['ty'],u,v)*S[1])*.05*(1-.6*frost)
    df=np.clip(L*1.0+bump*np.clip(L*4,0,1),0,1.4);tw=np.clip((L+.06)/.12,0,1)
    D=D*1.25+np.array([.0015,.006,.016],F)*w[...,None]
    if frost>0:
        la=np.abs(.5-v)*2;fr=np.clip((frost*2.6-.55-(1-la)*1.0+samp(_e['t'],u,v)*.9+samp(_e['f'],u,v)*.16-w*.25)/.35,0,1)
        ic=.62+.1*samp(_e['f'],u,v)*w+.06*samp(_e['f'],(u*3)%1,v);ic=(ic*(1-.75*samp(_e['k'],(u+.45)%1,v)*np.clip(w*1.2,0,1)))*np.clip(1+bump*3.5*(1-w),.45,1.5);ice=np.dstack([ic*.80,ic*.92,ic*1.0]);k=(fr*.93)[...,None];D=D*(1-k)+ice.astype(F)*k
    hv=nrm(S+np.array([0,0,1]));sp=np.clip(x*hv[0]+y*hv[1]+z*hv[2],0,1);sp=(sp**420*1.5+sp**70*.22)*w*(1-C)*(1-frost)
    sunc=np.dstack([np.ones_like(tw),.55+.45*np.clip(L*4,0,1),.32+.68*np.clip(L*3,0,1)])
    ca=np.clip(C*1.15-.04,0,1)**1.1*(1-.75*frost);sh=1-.45*np.clip(Cs-C*.3,0,1)*(1-frost)
    lit=(D*(df*sh)[...,None]*(1-ca[...,None])+ca[...,None]*(np.clip(L*.95+.05,0,1)*(.72+.28*np.clip(1-(Cs-C)*1.6,0,1.5)))[...,None]*.92)*sunc*1.9+sp[...,None]*np.array([1,.86,.66],F)*1.3
    mu=np.clip(z,.02,1);hz=(1-mu)**2.6*1.0+.05;lit=lit*(1-.55*hz[...,None])+hz[...,None]*np.array([.17,.40,.95],F)*(np.clip(L*1.5+.12,0,1))[...,None]*1.15
    dk=(D*.55*(1-ca[...,None]*.8)+ca[...,None]*.42)*np.array([.32+.24*frost,.52+.17*frost,1.],F)*(np.clip(.12+.70*z-.55*x+.15*y,0,1.3)*(1+bump*2.5).clip(.3,2))[...,None]*amb
    n=samp(_e['n'],u,v)**1.35*2.6+samp(_e['ng'],u,v)*.55;ng=(n*(1-ca*.72)*night*np.clip(z*2.2,0,1)*(1-tw*day))[...,None]*np.array([1.,.63,.27],F)*1.5
    c=lit*day+dk+ng
    alt=np.clip((r-1)*R,0,None);Lr=np.clip((x*S[0]+y*S[1])/np.maximum(r,1e-3)*1.6+.35,0,1)
    gl=(np.exp(-alt/(R*.011))*.95+np.exp(-alt/(R*.035))*.16)
    at=gl[...,None]*np.array([.20,.46,1.],F)*(Lr*day+amb*.35)[...,None]
    bg=stars() if st is None else st
    return c*ins+(bg+at)*(1-ins)
_p={}
def globe(name,cx,cy,R,lat,lon,sun,gain=1.,amb=0.,wrap=.0,st=None,tint=(1,1,1),bump=0.,sat=1.,rot=0):
    if name not in _p:
        a=lin(rd(P+name));g=a.mean(2,keepdims=True);a=np.clip(g+(a-g)*sat,0,1);a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).clip(0,1);r=np.random.default_rng(4)
        l=cv2.GaussianBlur(a.mean(2),(0,0),1.2);_p[name]=(pad(a),pad(cv2.Sobel(l,5,1,0,scale=1/8)),pad(cv2.Sobel(l,5,0,1,scale=1/8)))
    T,bx,by=_p[name];x,y,z,r,u,v=geo(cx,cy,R,lat,lon,rot);S=nrm(sun);L=x*S[0]+y*S[1]+z*S[2]
    if bump:L=L-(samp(bx,u,v)*S[0]-samp(by,u,v)*S[1])*bump*np.clip(z*2,0,1)
    L=np.clip((L+wrap)/(1+wrap),0,1.3);ins=np.clip((1-r)*R+.5,0,1)[...,None]
    c=samp(T,u,v)*np.array(tint,F)*(L*gain+amb)[...,None];return c*ins+(stars() if st is None else st)*(1-ins)
# --- Gunes: konveksiyon dokusu + aktif bolgeler + tac
_g={}
def fr(r,h,w,b,o,g=.6,an=1):
    return sum(cv2.resize(r.normal(size=(max(2,int(b*2**k*an)),2*b*2**k)).astype(F),(w,h),interpolation=cv2.INTER_CUBIC)*g**k for k in range(o))
def sunt():
    r=np.random.default_rng(11);h,w=2048,4096;yy,xx=np.mgrid[0:h,0:w].astype(F)
    n=lambda b,o,g:(lambda a:(a-a.mean())/a.std())(fr(r,h,w,b,o,g))
    wx,wy=n(10,6,.62),n(10,6,.62);wa=lambda a,k:cv2.remap(a,xx+wx*k,yy+wy*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    cell=1-np.abs(wa(n(150,3,.6),9));fil=1-np.abs(wa(n(14,7,.66),34));mid=wa(n(24,6,.7),22);big=wa(n(5,5,.6),40)
    lat=np.abs(np.arange(h)/h-.5)[:,None]*2;belt=np.exp(-((lat-.27)/.15)**2);act=np.clip(big*.8+belt*1.5-1.35,0,2.2)
    fl=np.clip(1-np.abs(wa(n(6,6,.62),60))*7,0,1)*np.clip(1-act,0,1)*np.clip(n(4,2,.5)*.8,0,1)
    b=.40+.10*cell+.13*fil+.10*mid+.05*big;b=b*(1-.55*fl)+act*(.55+.5*np.clip(fil,-1,1)+.3*np.clip(mid,-1,1.5));_g['s']=pad(np.clip(b,.03,3).astype(F));_g['h']=pad(cv2.GaussianBlur(np.clip(act,0,3),(0,0),14))
    a=fr(r,512,4096,20,5,.62,.12);a=(a-a.mean())/a.std();a=a*np.clip(np.minimum(np.arange(4096),4095-np.arange(4096))/200,0,1);_g['c']=pad(a.astype(F));q=fr(r,512,4096,60,6,.7,.3);q=q/q.std();q=q*np.clip(np.minimum(np.arange(4096),4095-np.arange(4096))/200,0,1);_g['p']=pad(q.astype(F))
RAMP=(np.array([0,.12,.3,.5,.75,1.1,1.8,3]),np.array([[0,0,0],[.06,.006,0],[.36,.05,.003],[.85,.20,.012],[1.3,.48,.05],[1.8,.95,.22],[2.5,1.9,.9],[3.4,3.1,2.4]]))
def sun(t,i,off=0.):
    if not _g:sunt()
    cx,cy,R=540,690,690*(1+.012*t);x,y,z,r,u,v=geo(cx,cy,R,-6,20+1.2*t,8)
    wob=lambda k,s:(k*np.sin(gx/37+t*s)*np.cos(gy/43-t*s*.8)/4096).astype(F)
    b=samp(_g['s'],(u+wob(1.2,2))%1,v+wob(1,1.7));h=samp(_g['h'],u,v);b=b*(.62+.38*z)+ (1-z)**5*.30
    # sonme: once kenar ve sakin bolgeler, en son aktif bolgeler
    k=np.clip(1.25-off*1.9+h*.35*(off<.98)+z*.18*(1-off),0,1) if off>0 else 1.;b=b*k
    ins=np.clip((1-r)*R/1.5+.5,0,1);th=(np.arctan2(gy-cy,gx-cx)/(2*np.pi)+.5)%1;al=np.clip(r-1,0,3)
    c=samp(_g['c'],th,np.clip(al*.45,0,.99));p=samp(_g['p'],(th+.0015*math.sin(t))%1,np.clip(al*3.2,0,.99))
    lk=max(0,1-off*1.35);cor=(np.exp(-al/.10)*.55+np.exp(-al/.38)*.17)*np.clip(1+.55*c,.15,3)+np.exp(-al/.028)*np.clip(.5+.75*p,0,3)*.5
    b=b*ins+cor*(1-ins)*lk
    q=np.dstack([np.interp(b,RAMP[0],RAMP[1][:,j]) for j in range(3)]).astype(F)
    s=cv2.resize(q,(W//8,H//8),interpolation=cv2.INTER_AREA);bl=cv2.resize(cv2.GaussianBlur(s,(0,0),4)*.5+cv2.GaussianBlur(s,(0,0),16)*.5,(W,H),interpolation=cv2.INTER_CUBIC)
    st=stars(900,500,1.35)*(1-ins[...,None])*(.15+.85*off)
    return q*.95+bl*.22+st*.9
