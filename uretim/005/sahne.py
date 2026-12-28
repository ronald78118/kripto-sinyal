# yagmur.c sarmalayicisi: araziler, deniz tayfi, semsiyeli siluetler, yagmur, simsek, hortum, orman, canlilar
import ctypes as C,numpy as np,os,math,cv2
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__));W,H=1080,1920;F=np.float32
CACHE=os.environ.get('CACHE','/home/claude/w/cache/');os.makedirs(CACHE,exist_ok=True)
VERI=os.environ.get('VERI','/home/claude/w/v/');NASA=os.environ.get('NASA','/home/claude/w/nasa/Images and Textures/')
L=C.CDLL(os.environ.get('SO','/home/claude/w/yagmur.so'));P=C.POINTER(C.c_float);p=lambda a:a.ctypes.data_as(P);fl=C.c_float
V3=[('sun',3),('key',3),('keyc',3),('amb',3)]
class K(C.Structure):
    _fields_=[(a,fl) for a in 'px py pz yaw foc hor lat t'.split()]+[(a,fl*n) for a,n in V3]+[(a,fl) for a in 'sunI sg ringI lutI nlut'.split()]+[('night',fl*3)]+[(a,fl) for a in 'ext exth fog fogh cov ch cs cwx starI sr'.split()]+[('rock',fl*3),('soil',fl*3)]+[(a,fl) for a in 'snow snh sea wet lit mode'.split()]
L.yuk.restype=fl;L.yuk.argtypes=[fl,fl];L.arazi.argtypes=[P,fl,fl];L.asindir.argtypes=[P,C.c_int,C.c_int,C.c_int];L.pisir.argtypes=[fl]*4;L.gokkur.argtypes=[fl]*4
L.yildiz.argtypes=[P,C.c_int,C.c_int];L.dalga.argtypes=[C.c_int,P,P,C.c_int,fl];L.ciz.argtypes=[C.POINTER(K),P,C.c_int,C.c_int,C.c_int,P,P]
L.doku.argtypes=[P,P,C.c_int,C.c_int];L.uzay.argtypes=[P]*5+[fl,fl,C.c_int,C.c_int,fl,fl,P]
class FT(C.Structure):_fields_=[('on',fl),('t',fl)]+[(a,fl*3) for a in('hz','zen','g')]+[(a,fl) for a in 'gaz gel gw cs con cur drift'.split()]+[('fl',fl*3)]+[(a,fl) for a in 'faz fel fw'.split()]+[('mud',fl*3)]+[(a,fl) for a in 'rip dere hk'.split()]
class HC(C.Structure):_fields_=[(a,fl) for a in 't foc hor dist cx base'.split()]+[(a,fl*3) for a in 'sun sc am un fl fp'.split()]
L.firtina.argtypes=[C.POINTER(FT)];L.akis.argtypes=[P];L.hucre.argtypes=[C.POINTER(HC),C.c_int,C.c_int,P];L.canli.argtypes=[C.POINTER(K),P,C.c_int,fl,fl,P,fl,C.c_int,C.c_int,P,P]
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
def arazi(ad): # (yukseklik m, hucre m, ayrinti)
    fn=CACHE+ad+'.npy';cell,damp={'yesil':(7,.9),'ova':(2,.06)}[ad]
    if not os.path.exists(fn):
        if ad=='yesil':
            import dag;h=dag.uret(31,N,cell,1650,.42,(1.1,2.6));h=cv2.GaussianBlur(np.pad(h,8,mode='wrap'),(0,0),1.0)[8:-8,8:-8];np.save(CACHE+'yesil_a.npy',dag.akis(h))
        if ad=='ova':h=nf(3,51,8,.42)*9+nf(24,52,5,.5)*.8
        h=np.ascontiguousarray(h.astype(F));np.save(fn+'.t.npy',h);os.replace(fn+'.t.npy',fn)
    if ad=='yesil':a=np.ascontiguousarray(np.load(CACHE+'yesil_a.npy').astype(F));L.akis(p(a))
    return np.load(fn),cell,damp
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
    q=FT();v=dict(on=1,t=0,hz=(.3,.36,.38),zen=(.05,.07,.08),g=(0,0,0),gaz=0,gel=0,gw=.5,cs=.55,con=.8,cur=.6,drift=.01,fl=(0,0,0),faz=0,fel=.3,fw=.4,mud=(.006,.016,.016),rip=0,dere=0,hk=5);v.update(k)
    for a,x in v.items():setattr(q,a,(fl*3)(*x) if isinstance(x,(tuple,list,np.ndarray)) else x)
    L.firtina(C.byref(q))
def hucre(W_,H_,**k):
    q=HC()
    for a,x in k.items():setattr(q,a,(fl*3)(*x) if isinstance(x,(tuple,list,np.ndarray)) else x)
    o=np.zeros((H_,W_,4),F);L.hucre(C.byref(q),W_,H_,p(o));return o
# ---- semsiyeli insan
def sem(h,t=0,ph=None,seed=1,acik=True,fener=False):
    q=4 if h<300 else 2;S=int(max(10,h*1.7))*q;m=Image.new('L',(S,S),0);d=ImageDraw.Draw(m);u=h*q;cx=S/2;by=S*.93;k=kisi(int(h),t,ph,seed*2+1);n=k.shape[0];k=Image.fromarray((k*255).astype(np.uint8)).resize((n*q,n*q),Image.LANCZOS);m.paste(k,(int(cx-n*q/2),int(by-n*q*.93)));d=ImageDraw.Draw(m);Q=lambda x,y:(cx+x*u,by-y*u)
    if acik:
        sw=.012*math.sin(t*2.1+seed);a=[(math.cos(z)*.43+sw*2,1.12+math.sin(z)*.235-.02*math.cos(z*1)+sw*math.cos(z)) for z in np.linspace(0,math.pi,40)];b=[]
        for i in range(6):
            x0=-.43+i*.1433;b+=[(x0+z*.1433+sw*2,1.12+.045*math.sin(math.pi*z)) for z in(0,.25,.5,.75)]
        d.polygon([Q(x,y) for x,y in a+b],fill=255);d.line([Q(sw*2,1.38),Q(.045,.70)],fill=255,width=max(1,int(u*.016)));d.line([Q(.115,.79),Q(.13,.66),Q(.045,.74)],fill=255,width=max(1,int(u*.06)),joint='curve')
    return np.array(m.resize((S//q,S//q),Image.LANCZOS)).astype(F)/255
def dur(im,s,x,y,hm,dep=None,z=None,M=None,yans=0,t=0,**k): # insan yerlestir (+ su yansimasi)
    kk={a:k.pop(a) for a in('ph','seed','acik') if a in k};g=L.yuk(x,y) if z is None else z;X,Y,f=izd(s,x,y,g-.02);M=sem(hm*s.foc/f,t,**kk) if M is None else M
    if yans:
        r=M[::-1].copy();n=r.shape[0];j=np.arange(n);dy=np.clip((j-n*.07)/(n*.25),0,1);dx=(np.sin(j*.35+t*5)*1.3+np.sin(j*.13-t*3)*2.2)*dy*max(.3,n/500);r=np.stack([np.roll(r[i],int(round(dx[i]))) for i in j]);r=cv2.GaussianBlur(r,(0,0),1+n*.002,sigmaY=1+n*.008)*yans*(1-.55*dy*j/n)[:,None];yapis(im,s,r.astype(F),X,Y,f,ay=.07,**{**k,'rim':0})
    yapis(im,s,M,X,Y,f,dep=dep,**k);return X,Y,f
# ---- isik kuresi (fener)
def isik(im,X,Y,r,c,sert=1.):
    R=int(r*5);x0,x1,y0,y1=max(0,int(X)-R),min(W,int(X)+R),max(0,int(Y)-R),min(H,int(Y)+R)
    if x1<=x0 or y1<=y0:return
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(F);d2=((xx-X)**2+(yy-Y)**2)/r/r;g=np.exp(-d2*9)*6*sert+.35*np.exp(-np.sqrt(d2)*1.6)*np.clip(1-np.sqrt(d2)/5,0,1);im[y0:y1,x0:x1]+=g[...,None]*np.array(c,F)
# ---- yagmur: hareket bulanikligi verilmis uc derinlik katmani (karolanir)
TW,TH=1400,2160;_r={}
def _kat(i,egim):
    if (i,egim) in _r:return _r[i,egim]
    r=np.random.default_rng(90+i);n,l,w,b=((5200,46,1.0,.55),(1500,120,1.5,.75),(210,330,3.4,.8))[i];m=np.zeros((TH,TW),F);q=8
    a=r.random((n,4))
    for x,y,z,v in a:
        L_=l*(.6+.8*z);X=x*TW;Y=y*TH
        for ox in(0,-TW):
            for oy in(0,-TH):
                A_=(X+ox,Y+oy);B_=(X+ox+egim*L_,Y+oy+L_)
                if B_[0]<-20 and A_[0]<-20 or B_[1]<0 or A_[1]>TH:continue
                t=np.zeros(1) if 0 else None;cv2.line(m,(int(A_[0]*q),int(A_[1]*q)),(int(B_[0]*q),int(B_[1]*q)),float(b*(.35+.65*v)),max(1,int(round(w*(.7+.6*z)))),cv2.LINE_AA,3)
    m=cv2.GaussianBlur(m,(0,0),(.55,.9,3.0)[i]);m=cv2.GaussianBlur(m,(0,0),.1,sigmaY=(3,8,22)[i]);_r[i,egim]=m;return m
def yagmur(o,t,g=1.,egim=.06,c=(.8,.95,1.),yer_=None,taban=.012,kat=(1,1,1)):
    bg=cv2.resize(cv2.GaussianBlur(cv2.resize(o.mean(2),(54,96),interpolation=cv2.INTER_AREA),(0,0),4),(W,H),interpolation=cv2.INTER_LINEAR);a=np.zeros((H,W),F)
    for i,(v,k) in enumerate(((1700,.40),(3300,.42),(7600,.34))):
        if not kat[i]:continue
        m=_kat(i,egim);y=int(-t*v)%TH;x=int(-t*v*egim+i*300)%TW;q=np.take(np.take(m,(np.arange(H)+y)%TH,0),(np.arange(W)+x)%TW,1);md=np.interp(np.arange(H),[0,H*.5,H],[1,1,.75]).astype(F)[:,None];a+=q*k*kat[i]*md
    a=np.clip(a*g,0,.8);o*=(1-a*.25)[...,None];o+=(a*(bg*.95+taban))[...,None]*np.array(c,F)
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
def hortum(im,X,Yalt,Yust,r0,t,koyu,acik,don=1.,egr=60,op=.92,seed=0):
    y0,y1=max(0,int(Yust)),int(Yalt);R=int(r0*9+abs(egr)*1.6);x0,x1=max(0,int(X-R)),min(W,int(X+R));yy,xx=np.mgrid[y0:y1,x0:x1].astype(F);v=(Yalt-yy)/(Yalt-Yust)
    cx=X+egr*np.sin(v*2.6+.25*t*.5+seed)*v+r0*.25*np.sin(v*9-t*1.3+seed);r=r0*(.62+.25*v+1.4*v**4+5.0*np.clip(v-.80,0,1)**1.6*3.2);s=(xx-cx)/r;a=np.arcsin(np.clip(s,-1,1))
    nz_=lambda fa,fv,sp:MAP((a*fa+t*sp*don+v*fv*.55+seed)*190,(v*fv+t*.10+seed*.7)*210)
    n=nz_(.8,2.2,1.5);n2=nz_(2.1,5.5,2.3);k=n*.65+n2*.35;m0=.80;k=(k-KN.mean())*2.2
    al=np.clip((1-np.abs(s)+k*.30)*3.2,0,1);al=al*al*(3-2*al)*op*np.clip((1.0-v)*4.5,0,1);sh=np.clip(.50+.42*s+k*.55,0,1.3)*(1-.25*(1-np.abs(np.clip(s,-1,1))));c=np.array(koyu,F)+sh[...,None]*(np.array(acik,F)-np.array(koyu,F));q=im[y0:y1,x0:x1];q[:]=q*(1-al[...,None])+c*al[...,None]
    # dipte serpinti
    Ry=r0*2.4;Rx=r0*3.4;a0,a1,b0,b1=max(0,int(X-Rx*1.6)),min(W,int(X+Rx*1.6)),int(Yalt-Ry*2),min(H,int(Yalt+Ry*.30));yy,xx=np.mgrid[b0:b1,a0:a1].astype(F);u=(xx-X)/Rx;w=(Yalt-yy)/Ry
    n=MAP((u*.6+t*.8*don+seed)*260,(w*.8+t*.55)*230)-KN.mean();e=np.exp(-u*u*2.4-np.clip(w,0,9)**1.3*1.5)*np.where(w<0,np.clip(1+w*3.4,0,1),1);al=np.clip(e*(1.0+n*3.2)*1.15-.06,0,.9)[...,None];q=im[b0:b1,a0:a1];q[:]=q*(1-al)+np.array(acik,F)*(1.05+n[...,None]*.9)*al
# ---- agac siluetleri (Triyas: kozalakli, egreltiler)
def _agac(tur,seed,h=1100):
    r=np.random.default_rng(seed);w=int(h*.75);q=2;m=np.zeros((h*q,w*q),np.uint8);X0=w*q/2;Hh=h*q
    P_=lambda x,y:(int(x*8),int(y*8));ln=lambda a,b,wd,v=255:cv2.line(m,P_(*a),P_(*b),v,max(1,int(wd)),cv2.LINE_AA,3)
    eg=r.uniform(-.03,.03)*Hh;tx=lambda f:X0+eg*f*f+math.sin(f*5+seed)*Hh*.004
    if tur=='cam': # semsiye tacli kozalakli (arokarya benzeri)
        top=.885;alt=r.uniform(.42,.62)
        for i in range(60):f=i/60*top;ln((tx(f),Hh*(1-f)),(tx(f+.02),Hh*(1-f-.02)),Hh*.020*(1-f*.82))
        for i in range(90):
            f=alt+(top-alt)*i/90;g=(f-alt)/(top-alt);R=Hh*(.21*(math.sin(math.pi*min(1,.18+.82*g))**.7)*(.75+.5*r.random()))*(1 if g<.8 else 1-.6*(g-.8)/.2);sg=1 if r.random()<.5 else -1;a=r.uniform(-.10,.42)+g*.25;x,y=tx(f),Hh*(1-f);n=12;pv=(x,y)
            R*=r.uniform(.45,1.)
            for j in range(n):
                s=(j+1)/n;nx=x+sg*R*s;ny=y-R*(a*s+.22*s*s);ln(pv,(nx,ny),Hh*.0032*(1-s*.7));pv=(nx,ny)
                if s>.25:
                    for _ in range(22):
                        l=Hh*.017*r.uniform(.5,1.3);z=r.uniform(-.4,3.5);ln((nx,ny),(nx+math.cos(z)*l,ny-math.sin(z)*l*.8),1.6*q)
                        cv2.ellipse(m,P_(nx+r.normal()*l*.95,ny-abs(r.normal())*l*.7),(int(l*8*.26),int(l*8*.11)),0,0,360,255,-1,cv2.LINE_AA,3)
    if tur=='sivri':
        for i in range(60):f=i/60*.98;ln((tx(f),Hh*(1-f)),(tx(f+.02),Hh*(1-f-.02)),Hh*.015*(1-f*.95))
        for i in range(170):
            f=.14+.84*i/170;R=Hh*.155*(1-f)**.75*r.uniform(.55,1.1);sg=1 if i%2 else -1;x,y=tx(f),Hh*(1-f);pv=(x,y);n=9
            for j in range(n):
                s=(j+1)/n;nx=x+sg*R*s;ny=y+R*(.34*s-.16*s*s)+r.normal()*1.5;ln(pv,(nx,ny),Hh*.0022);pv=(nx,ny)
                for _ in range(5):l=Hh*.012*r.uniform(.5,1.3);ln((nx,ny),(nx+r.normal()*l*.5,ny+l*abs(r.normal())),1.4*q)
    if tur=='egrelti': # agac egrelti
        top=.60
        for i in range(50):f=i/50*top;ln((tx(f),Hh*(1-f)),(tx(f+.013),Hh*(1-f-.013)),Hh*.026*(1-f*.4)*(1+.15*math.sin(f*160)))
        for i in range(34):
            z=math.pi*(i+.5)/34+r.normal()*.05;L_=Hh*r.uniform(.24,.36);x,y=tx(top),Hh*(1-top);n=44;pv=(x,y);vx,vy=math.cos(z),math.sin(z)*.95
            for j in range(n):
                s=(j+1)/n;nx=x+vx*L_*s;ny=y-vy*L_*s+L_*.62*s*s*(.55+.6*abs(vx));ln(pv,(nx,ny),Hh*.0028*(1-s*.8));dx,dy=nx-pv[0],ny-pv[1];dl=math.hypot(dx,dy)+1e-6;pv=(nx,ny);le=Hh*.040*math.sin(math.pi*min(1,.1+.9*s))**.6
                for sg in(1,-1):ln((nx,ny),(nx+(-dy*sg*.8+dx*.7)/dl*le*.8,ny+(dx*sg*.8+dy*.7)/dl*le*.8+le*.25),1.5*q)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(F)/255
_ag={}
def agac(tur,seed):
    fn=f'{CACHE}ag_{tur}_{seed}.npy'
    if (tur,seed) not in _ag:
        if not os.path.exists(fn):np.save(fn[:-4]+'.t.npy',(_agac(tur,seed)*255).astype(np.uint8));os.replace(fn[:-4]+'.t.npy',fn)
        _ag[tur,seed]=np.load(fn)
    return _ag[tur,seed]
def dik(im,X,Y,h,tur,seed,col,pusr,T,flip=False,t=0,dep=None,f=0,a=1.): # agaci yerlestir; T: puslanma gecirgenligi
    m=agac(tur,seed);sc=h/m.shape[0];w=max(2,int(m.shape[1]*sc));hh=max(2,int(h));M=np.array([[(-1 if flip else 1)*sc,.0,(w-1 if flip else 0)+(X-w/2)%1],[0,sc,Y%1]],F);sw=math.sin(t*.9+seed+X*.01)*.004;M[0,1]=-sw*(-1 if flip else 1);M[0,2]+=sw*h
    if sc<1:m=cv2.GaussianBlur(m,(0,0),.42/sc) if sc<.8 else m
    q=cv2.warpAffine(m,M,(w+2,hh+2),flags=cv2.INTER_LINEAR).astype(F)/255*a;x0=int(math.floor(X-w/2));y0=int(math.floor(Y-h));a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+w+2),min(H,y0+hh+2)
    if a1<=a0 or b1<=b0:return
    q=q[b0-y0:b1-y0,a0-x0:a1-x0,None];z=(np.arange(b0,b1)-y0)/h;Tz=(T*(1-.75*np.clip(z-.35,0,1)**1.5*(1-T*.6)))[:,None,None].astype(F);c=np.array(col,F)*Tz+np.array(pusr,F)*(1-Tz);im[b0:b1,a0:a1]=im[b0:b1,a0:a1]*(1-q)+c*q
# ---- dinozorlar (yuvarlak koniler). yerel: x ileri, y sol, z yukari; boy: metre
def _zincir(P_,R_):return [(*P_[i],R_[i],*P_[i+1],R_[i+1]) for i in range(len(P_)-1)]
def sauropod(ph,L_=1.,bas=0.,t=0,ce=1.): # uzun boyunlu
    s=lambda k:math.sin(ph+k);b=.05*math.sin(2*ph);Q=[];q=lambda a:[(x,y,z+b) for x,y,z in a]
    Q+=_zincir(q([(-1.75,0,3.05),(-.95,0,3.30),(.1,0,3.42),(1.1,0,3.35),(1.95,0,3.45)]),[.58,.86,.98,.86,.56])
    ny=[(1.95,0,3.50)];y=[.52];px,pz=1.95,3.50;n=14;yan=.35*math.sin(t*.35+ph*.2)
    for i in range(n):f=i/(n-1);a_=.62+.30*bas+.42*math.sin(f*math.pi*.9)-1.15*f**2.6;px+=.37*math.cos(a_);pz+=.37*math.sin(a_);ny.append((px,yan*f*f,pz));y.append(.44*(1-f)**1.25+.150)
    Q+=_zincir(q(ny),y);hx,hy,hz=ny[-1];Q+=_zincir(q([(hx-.05,hy,hz+.03),(hx+.24,hy,hz),(hx+.62,hy,hz-.17)]),[.17,.185,.085])
    ta=[(-1.75,0,3.05)];y=[.56];n=16
    for i in range(n):u=(i+1)/n;ta.append((-1.75-6.4*u,.8*math.sin(ph*.5+u*3.0)*u,3.05-1.25*math.sin(u*1.9)*(1-.25*u)+.35*u**3));y.append(.56*(1-u)**1.5+.030)
    Q+=_zincir(q(ta),y)
    for x0,z0,sd,k,r0 in((-1.15,2.85,.50,0,.44),(-1.15,2.85,-.50,math.pi,.44),(1.40,2.95,.46,-1.2,.33),(1.40,2.95,-.46,math.pi-1.2,.33)):
        w=ph+k;fx=.62*math.cos(w);lf=.34*max(0,-math.sin(w));kn=(x0+fx*.45+(.20 if x0<0 else -.10)+lf*.4,sd,1.50+lf*.55);an=(x0+fx,sd,.34+lf);Q+=_zincir([(x0,sd*.9,z0+b),kn,an,(x0+fx+.07,sd,.10+lf)],[r0,r0*.52,r0*.40,r0*.50])
    return np.array(Q,F)*ce
def teropod(ph,t=0,ce=1.): # iki ayakli, kucuk etcil
    b=.03*math.sin(2*ph);Q=[];q=lambda a:[(x,y,z+b) for x,y,z in a]
    Q+=_zincir(q([(-.35,0,1.05),(.05,0,1.08),(.55,0,1.10)]),[.17,.225,.19]);Q+=_zincir(q([(.55,0,1.12),(.78,0,1.28),(.90,0,1.48),(1.02,0,1.60)]),[.16,.115,.095,.10]);Q+=_zincir(q([(1.02,0,1.61),(1.18,0,1.60),(1.46,0,1.53)]),[.115,.10,.045])
    ta=[(-.35,0,1.05)];y=[.165]
    for i in range(8):u=(i+1)/8;ta.append((-.35-1.7*u,.22*math.sin(ph+u*2.8)*u,1.05+.02*u+.10*u*u));y.append(.165*(1-u)**1.1+.012)
    Q+=_zincir(q(ta),y)
    for sd,k in((.13,0),(-.13,math.pi)):
        w=ph+k;fx=.34*math.cos(w);lf=.22*max(0,-math.sin(w));Q+=_zincir([(-.10,sd,1.0+b),(.16+fx*.5+lf*.3,sd,.66+lf*.4),(-.10+fx,sd,.30+lf),(-.02+fx,sd,.05+lf*.8),(.18+fx,sd,.03+lf*.7)],[.135,.085,.045,.035,.022])
        Q+=_zincir(q([(.50,sd*.9,1.02),(.56,sd,.86),(.70,sd,.80)]),[.05,.032,.02])
    return np.array(Q,F)*ce
def canli(im,dep,s,Q,x,y,z,yon_,kk,sc,alb=(.10,.095,.075),sig=.5,yans=0.,t=0,ss_=1.25): # dondur, yerlestir; suda yansima
    c,n=math.cos(yon_),math.sin(yon_)
    def don(Q,sg):
        R=Q.copy()
        for k in(0,4):R[:,k]=Q[:,k]*c-Q[:,k+1]*n+x;R[:,k+1]=Q[:,k]*n+Q[:,k+1]*c+y;R[:,k+2]=sg*Q[:,k+2]+z
        return np.ascontiguousarray(R)
    f=(x-s.px)*math.cos(s.yaw)+(y-s.py)*math.sin(s.yaw);X=W/2+s.foc*((x-s.px)*math.sin(s.yaw)-(y-s.py)*math.cos(s.yaw))/f;R=s.foc*sc*9/f;q=ss_
    w,h=int(W*q),int(H*q)
    def cz(Q_,I):
        o=cv2.resize(I,(w,h),interpolation=cv2.INTER_LINEAR);d=cv2.resize(dep,(w,h),interpolation=cv2.INTER_NEAREST);s.foc*=q;s.hor*=q;d1=np.full_like(d,1e9);b=o.copy();L.canli(C.byref(s),p(Q_),len(Q_),kk,sc,p(A(*alb)),sig,w,h,p(b),p(d1));s.foc/=q;s.hor/=q;m=(d1<1e8).astype(F);return cv2.resize(b*m[...,None],(W,H),interpolation=cv2.INTER_AREA),cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA),cv2.resize(d1,(W,H),interpolation=cv2.INTER_NEAREST)
    if yans:
        b,m,_=cz(don(Q,-1),im);j=np.arange(H);xm=np.tile(np.arange(W,dtype=F),(H,1));a=np.clip((j-s.hor)/300,0,1)[:,None].astype(F);dx=(np.sin(j*.23+t*4)*2.+np.sin(j*.071-t*2.3)*4.)[:,None]*a;mp=(xm+dx).astype(F);my=np.tile(j[:,None].astype(F),(1,W));b=cv2.remap(cv2.GaussianBlur(b,(0,0),1.2,sigmaY=5),mp,my,1);m=cv2.remap(cv2.GaussianBlur(m,(0,0),1.2,sigmaY=5),mp,my,1);im*=(1-m*yans)[...,None];im+=b*yans
    b,m,d1=cz(don(Q,1),im);im*=(1-m)[...,None];im+=b;np.minimum(dep,d1,out=dep)
