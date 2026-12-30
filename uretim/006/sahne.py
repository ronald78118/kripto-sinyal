# volkan.c sarmalayicisi: volkan arazileri, lav, kul sutunu, siluetler, kivilcim, kul/kar yagisi, simsek, dev demirci, palmiye
import ctypes as C,numpy as np,os,math,cv2
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__));W,H=1080,1920;F=np.float32
CACHE=os.environ.get('CACHE','/home/claude/w/cache/');os.makedirs(CACHE,exist_ok=True)
VERI=os.environ.get('VERI','/home/claude/w/v/');NASA=os.environ.get('NASA','/home/claude/w/nasa/Images and Textures/')
L=C.CDLL(os.environ.get('SO','/home/claude/w/volkan.so'));P=C.POINTER(C.c_float);p=lambda a:a.ctypes.data_as(P);fl=C.c_float
V3=[('sun',3),('key',3),('keyc',3),('amb',3)]
class K(C.Structure):
    _fields_=[(a,fl) for a in 'px py pz yaw foc hor lat t'.split()]+[(a,fl*n) for a,n in V3]+[(a,fl) for a in 'sunI sg ringI lutI nlut'.split()]+[('night',fl*3)]+[(a,fl) for a in 'ext exth fog fogh cov ch cs cwx starI sr'.split()]+[('rock',fl*3),('soil',fl*3)]+[(a,fl) for a in 'snow snh sea wet lit mode'.split()]
L.yuk.restype=fl;L.yuk.argtypes=[fl,fl];L.arazi.argtypes=[P,fl,fl];L.asindir.argtypes=[P,C.c_int,C.c_int,C.c_int];L.pisir.argtypes=[fl]*4;L.gokkur.argtypes=[fl]*4
L.yildiz.argtypes=[P,C.c_int,C.c_int];L.dalga.argtypes=[C.c_int,P,P,C.c_int,fl];L.ciz.argtypes=[C.POINTER(K),P,C.c_int,C.c_int,C.c_int,P,P]
L.doku.argtypes=[P,P,C.c_int,C.c_int];L.uzay.argtypes=[P]*5+[fl,fl,C.c_int,C.c_int,fl,fl,P]
class FT(C.Structure):_fields_=[('on',fl),('t',fl)]+[(a,fl*3) for a in('hz','zen','g')]+[(a,fl) for a in 'gaz gel gw cs con cur drift'.split()]+[('fl',fl*3)]+[(a,fl) for a in 'faz fel fw'.split()]+[('mud',fl*3)]+[(a,fl) for a in 'rip dere hk lava golet'.split()]+[('pl',fl*3),('pc',fl*3),('pr',fl)]
class HC(C.Structure):_fields_=[(a,fl) for a in 't foc hor dist cx base'.split()]+[(a,fl*3) for a in 'sun sc am un fl fp'.split()]
L.firtina.argtypes=[C.POINTER(FT)];L.akis.argtypes=[P];L.hucre.argtypes=[C.POINTER(HC),C.c_int,C.c_int,P];L.canli.argtypes=[C.POINTER(K),P,C.c_int,fl,fl,P,fl,C.c_int,C.c_int,P,P]
L.isima.argtypes=[P];L.ecol.argtypes=[fl]*3
class PL(C.Structure):_fields_=[(a,fl) for a in 't foc hor cx by dist r0 k top um wx v L gain dens hg'.split()]+[(a,fl*3) for a in 'sun sc am un fl fp'.split()]
L.duman.argtypes=[C.POINTER(PL),C.c_int,C.c_int,P]
L.tohum();A=lambda *v:np.array(v,F)
def sm(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def yon(az,el):a,e=math.radians(az),math.radians(el);return (math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))  # az: 0 dogu, 90 kuzey
def gunes(lat,dec,ha): # saat acisi (derece, ogle 0, ogleden sonra +) -> yerel yon (dogu,kuzey,yukari)
    a,d,h=(math.radians(v) for v in(lat,dec,ha));return (-math.cos(d)*math.sin(h),math.sin(d)*math.cos(a)-math.cos(d)*math.cos(h)*math.sin(a),math.sin(d)*math.sin(a)+math.cos(d)*math.cos(h)*math.cos(a))
VAR=dict(lat=0,t=0,sun=yon(0,20),key=yon(0,20),keyc=(1,1,1),amb=(.1,.12,.16),sunI=60,sg=1,ringI=.3,lutI=1,nlut=0,night=(0,0,0),ext=2e-5,exth=1800,fog=0,fogh=60,cov=0,ch=1,cs=.6,cwx=0,starI=0,sr=.0048,rock=(.115,.105,.10),soil=(.12,.12,.08),snow=0,snh=1500,sea=-1e5,wet=0,lit=0,mode=0)
def kam(**k):
    s=K()
    for a,v in {**VAR,**k}.items():
        if isinstance(v,(tuple,list,np.ndarray)):v=(fl*3)(*[float(q) for q in v])
        setattr(s,a,v)
    s.yaw=math.radians(s.yaw);s.lat=math.radians(s.lat);return s
_g=[None]
def gok(s,bm=4e-6,g=.76):
    q=(round(math.degrees(math.asin(s.sun[2])),2),bm,g,round(math.degrees(math.asin(s.key[2])),1))
    if _g[0]!=q:L.gokkur(math.radians(q[0]),bm,g,math.radians(q[3]));_g[0]=q
_st=[]
def yildiz():
    if not _st:
        a=cv2.imread(NASA+'Tycho Star Map/Tycho Star Map.jpg').astype(F).mean(2);a=np.clip(a-np.percentile(a,88),0,255)/255;_st.append(np.ascontiguousarray(a**1.5));L.yildiz(p(_st[0]),a.shape[1],a.shape[0])
N=2048
def nf(b,seed,o=9,g=.5,ridge=False): # karolanabilir gurultu
    r=np.random.default_rng(seed);s=np.zeros((N,N),F);a=1.;w=np.ones((N,N),F);n=b
    for i in range(o):
        if n>N:break
        q=np.tile(r.random((n,n)).astype(F),(1,1));q=np.pad(q,4,mode='wrap');k=N/n;m=cv2.warpAffine(q,np.array([[1/k,0,4],[0,1/k,4]],F),(N,N),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)*2-1
        if ridge:m=(1-np.abs(m)*1.6).clip(0,1)**2;s+=a*m*w;w=np.clip(m*1.7,0,1)
        else:s+=a*m
        a*=g;n*=2
    return s
from araziler import AR
def arazi(ad): # (yukseklik m, hucre m, ayrinti, lav, isima)
    fn=CACHE+ad+'.npz'
    if not os.path.exists(fn):np.savez(fn[:-4]+'.t.npz',**AR[ad]());os.replace(fn[:-4]+'.t.npz',fn)
    q=np.load(fn);z=lambda k:np.ascontiguousarray(q[k].astype(F)) if k in q else np.zeros((N,N),F)
    L.akis(p(z('lav')));L.isima(p(z('isi')));return z('h'),float(q['cell']),float(q['damp'])
_a=[None,None,None]
def kur(ad,key,soft=.03,fn=None):
    if _a[0]!=ad:
        h,c,d=arazi(ad);h=fn(h,c) if fn else h;_a[2]=np.ascontiguousarray(h.astype(F));L.arazi(p(_a[2]),c,d);_a[0]=ad;_a[1]=None
    q=tuple(round(v,3) for v in key)
    if _a[1]!=q:L.pisir(*key,soft);_a[1]=q
_w={}
def deniz(t,U=9.,wd=0.,amp=1.):
    n=512
    for ti,(Lm,seed) in enumerate(((520.,3),(41.,4))):
        if (ti,U) not in _w:
            r=np.random.default_rng(seed);k=np.fft.fftfreq(n,Lm/n)*2*np.pi;kx,ky=np.meshgrid(k,k);kk=np.hypot(kx,ky);kk[0,0]=1;Lw=U*U/9.81;c=(kx*math.cos(wd)+ky*math.sin(wd))/kk
            Ph=np.exp(-1/(kk*Lw)**2)/kk**4*(c*c*.85+.15)*np.where(c<0,.25,1)*np.exp(-(kk*.012)**2);lo,hi=(0,2*np.pi/Lm*110) if ti==0 else (2*np.pi/520*110,1e9);Ph*=(kk>=lo)&(kk<hi);Ph[0,0]=0
            h0=(r.normal(size=(n,n))+1j*r.normal(size=(n,n)))*np.sqrt(Ph*.0081/2/2)*2*np.pi/Lm;_w[ti,U]=(h0,np.conj(np.roll(h0[::-1,::-1],1,(0,1))),kx,ky,np.sqrt(9.81*kk))
        h0,hc,kx,ky,w=_w[ti,U];h=(h0*np.exp(-1j*w*t)+hc*np.exp(1j*w*t))*amp;sx=np.fft.ifft2(1j*kx*h).real*n*n;sy=np.fft.ifft2(1j*ky*h).real*n*n;L.dalga(ti,p(np.ascontiguousarray(sx.astype(F))),p(np.ascontiguousarray(sy.astype(F))),n,Lm)
SS=float(os.environ.get('SS','1.4'))
def ciz(s,B=None,ss=None,satir=H):
    q=ss or SS;w,h=int(W*q),int(satir*q);s.foc*=q;s.hor*=q;o=np.zeros((h,w,3),F);d=np.zeros((h,w),F);b=np.array(B if B is not None else np.zeros((1,6)),F);L.ciz(C.byref(s),p(b),0 if B is None else len(b),w,h,p(o),p(d))
    s.foc/=q;s.hor/=q;o=np.nan_to_num(o,copy=False,nan=0,posinf=30,neginf=0);o,d=cv2.resize(np.minimum(o,30),(W,satir),interpolation=cv2.INTER_AREA),cv2.resize(d,(W,satir),interpolation=cv2.INTER_NEAREST)
    if satir<H:o=np.concatenate([o,np.zeros((H-satir,W,3),F)]);d=np.concatenate([d,np.zeros((H-satir,W),F)])
    return o,d
def izd(s,x,y,z):
    c,n=math.cos(s.yaw),math.sin(s.yaw);a,b=x-s.px,y-s.py;f=a*c+b*n;r=a*n-b*c;return W/2+s.foc*r/f,s.hor-s.foc*(z-s.pz)/f,f
def yer(s,X,Y,zmax=4000):
    la=(X-W/2)/s.foc;sl=(s.hor-Y)/s.foc;c,n=math.cos(s.yaw),math.sin(s.yaw);z=2.
    while z<zmax:
        x,y=s.px+z*(c+n*la),s.py+z*(n-c*la)
        if s.pz+sl*z<=L.yuk(x,y):break
        z+=.1+z*.002
    return x,y
def egri(pts):
    n=len(pts);o=[]
    for i in range(n):
        a,b,c,e=(np.array(pts[(i+k)%n],float) for k in(-1,0,1,2))
        for z in(0,.25,.5,.75):o.append(tuple(.5*((2*b)+(c-a)*z+(2*a-5*b+4*c-e)*z*z+(3*b-a-3*c+e)*z**3)))
    return o
def kisi(h,t=0,ph=None,seed=0,fener=False,oturan=False): # arkadan gorunen, kapusonlu kabanli insan. ph: yuruyus evresi
    q=4 if h<300 else 2;S=max(8,int(h*1.4))*q;m=Image.new('L',(S,S),0);d=ImageDraw.Draw(m);u=h*q;cx=S/2;by=S*.93;w=lambda k,a:a*math.sin(t*4.1+k*1.7+seed)+a*.6*math.sin(t*7.3+k*2.9+seed*2)
    Q=lambda x,y:(cx+x*u,by-y*u);st=0 if ph is None else math.sin(ph);bob=0 if ph is None else .010*abs(math.cos(ph))
    for sg in(1,-1):
        fx=sg*.045+st*sg*.012;up=max(0,sg*st)*.035;d.line([Q(sg*.05,.46),Q(fx*1.05,.24+up),Q(fx,.02+up)],fill=255,width=max(1,int(u*.078)),joint='curve');d.ellipse([*Q(fx-.045+sg*.01,.055+up),*Q(fx+.045+sg*.01,-.005+up)],fill=255)
    k=[(-.115,.44),(-.125,.62),(-.135,.76),(-.095,.835),(-.045,.86),(.045,.86),(.095,.835),(.135,.76),(.125,.62),(.118+w(1,.006),.44),(.06+w(2,.006),.405),(-.05+w(3,.006),.41)];d.polygon([Q(x,y+bob) for x,y in egri(k)],fill=255)
    for sg in(1,-1):
        sw=st*sg*.03;d.line([Q(sg*.115,.79+bob),Q(sg*.150,.62+bob),Q(sg*(.150)+sw*.4,.46+bob+abs(sw)*.4)],fill=255,width=max(1,int(u*.066)),joint='curve')
    d.polygon([Q(x,y+bob) for x,y in egri([(-.060,.86),(-.066,.92),(-.048,.975),(0,.995),(.048,.975),(.066,.92),(.060,.86),(0,.83)])],fill=255)
    if seed%2==0:d.rounded_rectangle([*Q(-.085,.80+bob),*Q(.085,.55+bob)],radius=u*.03,fill=255)
    return np.array(m.resize((S//q,S//q),Image.LANCZOS)).astype(F)/255
def yapis(im,s,M,X,Y,f,col=(.01,.012,.016),rim=0,rc=(1,1,1),pusr=None,ay=.93,dep=None):
    n,k=M.shape;x0=int(round(X-k/2));y0=int(round(Y-n*ay));a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+k),min(H,y0+n)
    if a1<=a0 or b1<=b0:return
    m=M[b0-y0:b1-y0,a0-x0:a1-x0].copy()
    if dep is not None:m*=(dep[b0:b1,a0:a1]>f*.97)
    T=math.exp(-f*(s.ext+s.fog*.5));c=np.array(col,F)*T+(np.array(pusr,F)*(1-T) if pusr is not None else 0);R=np.broadcast_to(c,m.shape+(3,)).copy()
    if rim:e=np.clip(M-cv2.GaussianBlur(np.roll(M,int(max(1,n*.012))*(1 if rim>0 else -1),1),(0,0),max(.6,n*.006)),0,1)[b0-y0:b1-y0,a0-x0:a1-x0];R+=e[...,None]*np.array(rc,F)*abs(rim)
    im[b0:b1,a0:a1]=im[b0:b1,a0:a1]*(1-m[...,None])+R*m[...,None]
def adam(im,s,x,y,hm,dep=None,sink=.03,**k):
    kk={a:k.pop(a) for a in('t','ph','seed') if a in k};g=L.yuk(x,y);X,Y,f=izd(s,x,y,g-sink);yapis(im,s,kisi(hm*s.foc/f,**kk),X,Y,f,dep=dep,**k);return X,Y,f
def aces(c):c=np.maximum(c,0);return np.clip(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0,1)**(1/2.2)
def gokyuzu(**k): # kapali firtina gogu
    q=FT();v=dict(on=1,t=0,hz=(.3,.36,.38),zen=(.05,.07,.08),g=(0,0,0),gaz=0,gel=0,gw=.5,cs=.55,con=.8,cur=.6,drift=.01,fl=(0,0,0),faz=0,fel=.3,fw=.4,mud=(.006,.016,.016),rip=0,dere=0,hk=5,lava=0,golet=0,pl=(0,0,0),pc=(0,0,0),pr=0);v.update(k)
    for a,x in v.items():setattr(q,a,(fl*3)(*x) if isinstance(x,(tuple,list,np.ndarray)) else x)
    L.firtina(C.byref(q))
def hucre(W_,H_,**k):
    q=HC()
    for a,x in k.items():setattr(q,a,(fl*3)(*x) if isinstance(x,(tuple,list,np.ndarray)) else x)
    o=np.zeros((H_,W_,4),F);L.hucre(C.byref(q),W_,H_,p(o));return o
# ---- isik kuresi (fener)
def isik(im,X,Y,r,c,sert=1.):
    R=int(r*5);x0,x1,y0,y1=max(0,int(X)-R),min(W,int(X)+R),max(0,int(Y)-R),min(H,int(Y)+R)
    if x1<=x0 or y1<=y0:return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(F);d2=((xx-X)**2+(yy-Y)**2)/r/r;g=np.exp(-d2*9)*6*sert+.35*np.exp(-np.sqrt(d2)*1.6)*np.clip(1-np.sqrt(d2)/5,0,1);im[y0:y1,x0:x1]+=g[...,None]*np.array(c,F)
# ---- simsek
def zarf(t,t0): # titrek parlama
    u=t-t0;return 0. if u<0 or u>.75 else (math.exp(-u*9)*(1 if u<.07 else .45+.55*(math.sin(u*71)>.1))+.55*math.exp(-((u-.24)/.045)**2))
def cakma(im,P0,P1,seed,g,c=(.80,.90,1.15),w=1.6,dal=5):
    if g<.03:return
    r=np.random.default_rng(seed);a=np.zeros((H,W),F)
    def yolu(A_,B_,k):
        pts=[np.array(A_,float),np.array(B_,float)];d=np.linalg.norm(pts[1]-pts[0])*k
        while len(pts)<130:
            n=[]
            for i in range(len(pts)-1):
                q=pts[i+1]-pts[i];n+=[pts[i],(pts[i]+pts[i+1])/2+np.array([-q[1],q[0]])/(np.linalg.norm(q)+1e-6)*r.normal()*d]
            pts=n+[pts[-1]];d*=.56
        return pts
    an=yolu(P0,P1,.11);L_=[(an,1.,w)]
    for i in range(dal):
        j=r.integers(15,len(an)*3//4);v=np.array(P1,float)-np.array(P0,float);l=r.uniform(.15,.42);e=an[j]+np.array([v[0]*l+r.choice([-1,1])*abs(v[1])*l*r.uniform(.4,.9),v[1]*l]);L_.append((yolu(an[j],e,.13),.35,w*.55))
    for pts,b,ww in L_:
        n=len(pts)
        for i in range(n-1):cv2.line(a,tuple(int(v*8) for v in pts[i]),tuple(int(v*8) for v in pts[i+1]),float(b*(1-.55*i/n if b<1 else 1)),max(1,int(round(ww))),cv2.LINE_AA,3)
    q=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);gl=cv2.resize(cv2.GaussianBlur(q,(0,0),3)*1.3+cv2.GaussianBlur(q,(0,0),16)*2.2,(W,H));im+=((cv2.GaussianBlur(a,(0,0),.7)*5+gl)*g)[...,None]*np.array(c,F)
# ---- su hortumu: donen koni, uzakligi pusla
KN=cv2.resize(nf(8,60,8,.55),(1024,1024),interpolation=cv2.INTER_AREA);KN=np.clip((KN-KN.mean())/KN.std()*.155+.5,0,1).astype(F)
WR=cv2.BORDER_WRAP
MAP=lambda a,b:cv2.remap(KN,np.asarray(a,F)%1024,np.asarray(b,F)%1024,cv2.INTER_LINEAR,borderMode=WR)
def canli(im,dep,s,Q,x,y,z,yon_,kk,sc,alb=(.10,.095,.075),sig=.5,yans=0.,t=0,ss_=1.25): # dondur, yerlestir; suda yansima
    c,n=math.cos(yon_),math.sin(yon_)
    def don(Q,sg):
        R=Q.copy()
        for k in(0,4):R[:,k]=Q[:,k]*c-Q[:,k+1]*n+x;R[:,k+1]=Q[:,k]*n+Q[:,k+1]*c+y;R[:,k+2]=sg*Q[:,k+2]+z
        return np.ascontiguousarray(R)
    f=(x-s.px)*math.cos(s.yaw)+(y-s.py)*math.sin(s.yaw);X=W/2+s.foc*((x-s.px)*math.sin(s.yaw)-(y-s.py)*math.cos(s.yaw))/f;R=s.foc*sc*9/f;q=ss_
    w,h=int(W*q),int(H*q)
    def cz(Q_,I):
        o=cv2.resize(I,(w,h),interpolation=cv2.INTER_LINEAR);d=cv2.resize(dep,(w,h),interpolation=cv2.INTER_NEAREST);s.foc*=q;s.hor*=q;d1=np.full_like(d,1e9);b=o.copy();L.canli(C.byref(s),p(Q_),len(Q_),kk,sc,p(A(*alb)),sig,w,h,p(b),p(d1));s.foc/=q;s.hor/=q;m=((d1<1e8)&(d1<d*1.002)).astype(F);d1=np.where(m>0,d1,1e9).astype(F);return cv2.resize(b*m[...,None],(W,H),interpolation=cv2.INTER_AREA),cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA),cv2.resize(d1,(W,H),interpolation=cv2.INTER_NEAREST)
    if yans:
        b,m,_=cz(don(Q,-1),im);j=np.arange(H);xm=np.tile(np.arange(W,dtype=F),(H,1));a=np.clip((j-s.hor)/300,0,1)[:,None].astype(F);dx=(np.sin(j*.23+t*4)*2.+np.sin(j*.071-t*2.3)*4.)[:,None]*a;mp=(xm+dx).astype(F);my=np.tile(j[:,None].astype(F),(1,W));b=cv2.remap(cv2.GaussianBlur(b,(0,0),1.2,sigmaY=5),mp,my,1);m=cv2.remap(cv2.GaussianBlur(m,(0,0),1.2,sigmaY=5),mp,my,1);im*=(1-m*yans)[...,None];im+=b*yans
    b,m,d1=cz(don(Q,1),im);im*=(1-m)[...,None];im+=b;np.minimum(dep,d1,out=dep)

_h=[0]
def duman(o,maske,ks,s,q=2.5,T=None,**k): # kul sutununu goruntuye bindir. maske: 1=gok (onunu kapatan arazi yok)
    if not _h[0]:L.hacim();_h[0]=1
    v=dict(t=0,cx=0,by=1.,dist=6.,r0=.3,k=.2,top=6,um=0,wx=0,v=.12,L=2.,gain=3,dens=3.2,hg=.8,sun=(-.6,.3,.2),sc=(1,1,1),am=(.1,.1,.1),un=(0,0,0),fl=(0,0,0),fp=(0,0,0));v.update(k);c=PL()
    for a,x in v.items():setattr(c,a,(fl*3)(*x) if isinstance(x,(tuple,list,np.ndarray)) else x)
    w,h=int(W/q),int(H/q);c.foc=s.foc/q;c.hor=s.hor/q;g=np.zeros((h,w,4),F);L.duman(C.byref(c),w,h,p(g));g=cv2.GaussianBlur(g,(0,0),.8);g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,30);al=g[...,3:].clip(0,1)
    if T is not None:
        Tr,hz=T;g[...,:3]=g[...,:3]*Tr+np.array(hz,F)*al*(1-Tr)
    m=maske[...,None].astype(F);n=o*(1-al)+g[...,:3];o[:]=o*(1-m)+n*m;return al[...,0]*maske
# ---- parcaciklar
def kor_(T):T=np.clip(T,0,1.3);return np.stack([4.2*T**1.7,2.5*T**3.1,1.15*T**5.2],-1)
def kul(o,t,n=700,c=(.5,.5,.5),v=60,rz=25,seed=3,boy=(1.0,3.2),g=.55,bok=14): # yavas inen kul/kar taneleri (derinlikli, on planda bulanik)
    r=np.random.default_rng(seed);a=np.zeros((H,W),F);x,y,z,f1,f2=r.random((5,n));q=8
    for i in range(n):
        d=.35+z[i]**2.2*1.65;X=(x[i]*(W+200)+rz*d*t+12*d*math.sin(t*(.8+f1[i])+f2[i]*6))%(W+200)-100;Y=(y[i]*(H+200)+v*d*t)%(H+200)-100;R=(boy[0]+(boy[1]-boy[0])*f1[i])*d;cv2.ellipse(a,(int(X*q),int(Y*q)),(int(R*q),int(R*q*(.55+.45*f2[i]))),f2[i]*180+t*40,0,360,float(g*(.5+.5*f1[i])),-1,cv2.LINE_AA,3)
    a=cv2.GaussianBlur(a,(0,0),.7);r=np.random.default_rng(seed+1);b=np.zeros((H//4,W//4),F)
    for i in range(bok):
        X=(r.random()*(W+400)+rz*3*t*(1+r.random()))%(W+400)-200;Y=(r.random()*(H+400)+v*(3+2*r.random())*t)%(H+400)-200;R=r.uniform(9,26)/4;e=np.zeros_like(b);cv2.circle(e,(int(X*2),int(Y*2)),int(R*8),float(r.uniform(.05,.16)),-1,cv2.LINE_AA,3);b+=e
    a=np.clip(a+cv2.resize(cv2.GaussianBlur(b,(0,0),1.6),(W,H)),0,.9)[...,None];o[:]=o*(1-a)+a*np.array(c,F)
def kivilcim(o,t,n,x0,x1,y0,y1,yuks=700,hiz=.35,seed=5,g=1.,boy=1.6,rz=60): # yukselen korlar, hareket izli
    r=np.random.default_rng(seed);a=np.zeros((H,W,3),F);q=8
    for i in range(n):
        f1,f2,f3,f4,f5=r.random(5);u=(t*hiz*(.6+.8*f1)+f2)%1.;X=lambda u:x0+(x1-x0)*f3+rz*u*(.5+f4)+(16+24*f5)*math.sin(u*9*(1+f1)+f4*6);Y=lambda u:y0+(y1-y0)*f5-yuks*(.5+f1)*u**.9;e=(1-u)**1.2*min(1,u*8);du=.010;c=kor_(np.array(.40+.55*e))*e*g*(.4+f4)
        cv2.line(a,(int(X(u)*q),int(Y(u)*q)),(int(X(u+du)*q),int(Y(u+du)*q)),tuple(float(v) for v in c),max(1,int(round(boy*(.6+f5)))),cv2.LINE_AA,3)
    o+=cv2.GaussianBlur(a,(0,0),.7)*1.6
def patlama(o,u,X,Y,n=130,seed=1,g=1.,hiz=900,om=.9,yer=1080.): # cekic darbesi kivilcimlari (balistik)
    if u<0 or u>om*1.6:return
    r=np.random.default_rng(seed);a=np.zeros((H,W,3),F);q=8
    for i in range(n):
        an=r.uniform(-.15,math.pi+.15);v=hiz*r.uniform(.25,1.)**1.2;l=om*r.uniform(.5,1.5);e=max(0,1-u/l)
        if e<=0:continue
        P_=lambda w:(X+math.cos(an)*v*w*(1-.25*w),Y-math.sin(an)*v*.85*w*(1-.2*w)+.5*yer*w*w);A_,B_=P_(max(0,u-.028)),P_(u);c=kor_(np.array(.42+.6*e))*g*e**.5;cv2.line(a,tuple(int(z*q) for z in A_),tuple(int(z*q) for z in B_),tuple(float(z) for z in c),2 if r.random()<.35 else 1,cv2.LINE_AA,3)
    o+=cv2.GaussianBlur(a,(0,0),.8)*1.8+cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))*1.5
def sis(o,t,y0,h,c,g=.6,hz=20,seed=0,sc=.5,m=None): # suruklenen duman/buhar bandi
    yy=np.arange(h,dtype=F);q=MAP(np.tile(np.arange(W,dtype=F),(h,1))*sc+t*hz+311*seed,np.tile((yy*sc*2.1+97*seed-t*hz*.35)[:,None],(1,W)));q2=MAP(np.tile(np.arange(W,dtype=F),(h,1))*sc*2.7+t*hz*1.7+51*seed,np.tile((yy*sc*5-t*hz*.6)[:,None],(1,W)));k=np.clip((q*.7+q2*.3-KN.mean()+.07)*2.6,0,1)*np.sin(np.linspace(0,math.pi,h))[:,None]*g;a0,b0=max(0,y0),min(H,y0+h);k=k[a0-y0:b0-y0]
    if m is not None:k=k*m[a0:b0]
    k=k[...,None].astype(F);o[a0:b0]=o[a0:b0]*(1-k)+k*np.array(c,F)
