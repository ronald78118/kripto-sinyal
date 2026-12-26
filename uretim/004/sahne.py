# halka.c sarmalayicisi, araziler (asindirilmis, onbellekli), deniz tayfi, siluetler
import ctypes as C,numpy as np,os,math,cv2
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__));W,H=1080,1920;F=np.float32
CACHE=os.environ.get('CACHE','/home/claude/w/cache/');os.makedirs(CACHE,exist_ok=True)
VERI=os.environ.get('VERI','/home/claude/w/v/');NASA=os.environ.get('NASA','/home/claude/w/nasa/Images and Textures/')
L=C.CDLL(os.environ.get('SO',HERE+'/halka.so'));P=C.POINTER(C.c_float);p=lambda a:a.ctypes.data_as(P);fl=C.c_float
V3=[('sun',3),('key',3),('keyc',3),('amb',3)]
class K(C.Structure):
    _fields_=[(a,fl) for a in 'px py pz yaw foc hor lat t'.split()]+[(a,fl*n) for a,n in V3]+[(a,fl) for a in 'sunI sg ringI lutI nlut'.split()]+[('night',fl*3)]+[(a,fl) for a in 'ext exth fog fogh cov ch cs cwx starI sr'.split()]+[('rock',fl*3),('soil',fl*3)]+[(a,fl) for a in 'snow snh sea wet lit mode'.split()]
L.yuk.restype=fl;L.yuk.argtypes=[fl,fl];L.arazi.argtypes=[P,fl,fl];L.asindir.argtypes=[P,C.c_int,C.c_int,C.c_int];L.pisir.argtypes=[fl]*4;L.gokkur.argtypes=[fl]*4
L.yildiz.argtypes=[P,C.c_int,C.c_int];L.dalga.argtypes=[C.c_int,P,P,C.c_int,fl];L.ciz.argtypes=[C.POINTER(K),P,C.c_int,C.c_int,C.c_int,P,P]
L.taslar.argtypes=[C.POINTER(K),P,C.c_int,C.c_int,C.c_int,P,P];L.doku.argtypes=[P,P,C.c_int,C.c_int];L.uzay.argtypes=[P]*5+[fl,fl,C.c_int,C.c_int,fl,fl,P];L.kayalar.argtypes=[P,C.c_int,P,P,fl,C.c_int,C.c_int,fl,P,P,fl,fl]
L.tohum();L.halkakur();A=lambda *v:np.array(v,F)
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
    fn=CACHE+ad+'.npy'
    cell,damp={'dag':(12,1.),'kiyi':(3,.8),'buz':(4,.05),'ova':(2,.10),'ilkel':(11,1.2)}[ad]
    if not os.path.exists(fn):
        if ad in('dag','ilkel'):
            import dag;h=dag.uret(*((3,N,cell,2700) if ad=='dag' else (8,N,cell,2600,.5,(.6,1.7))));h=np.ascontiguousarray(h/(cell*330.));h+=nf(48,7,6,.55,True)*.012*np.clip(h*3,0,1);dr=350000;e=330
        if ad=='kiyi':h=nf(4,21,8,.5)*.20+nf(9,22,7,.5,True)*.10;h=np.tanh((h-.06)*9)*.10+np.clip(h-.06,0,1)*.25;dr=500000;e=600
        if ad=='buz':h=nf(5,41,5)*.020+nf(40,42,6,.5,True)*.012*np.clip(nf(6,43,3)+.1,0,1);dr=0;e=600
        if ad=='ova':h=nf(4,51,8,.45)*.05;dr=250000;e=400
        h=np.ascontiguousarray(h.astype(F))
        if dr:L.asindir(p(h),dr,90,5)
        h=np.ascontiguousarray(cv2.GaussianBlur(np.pad(h,8,mode='wrap'),(0,0),1.1)[8:-8,8:-8]) if ad in('dag','ilkel') else h
        h*=cell*e;np.save(fn+'.t.npy',h);os.replace(fn+'.t.npy',fn)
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
def ciz(s,B=None,taslar=None,ss=None,satir=H):
    q=ss or SS;w,h=int(W*q),int(satir*q);s.foc*=q;s.hor*=q;o=np.zeros((h,w,3),F);d=np.zeros((h,w),F);b=np.array(B if B is not None else np.zeros((1,6)),F);L.ciz(C.byref(s),p(b),0 if B is None else len(b),w,h,p(o),p(d))
    if taslar is not None:T=np.array(taslar,F);L.taslar(C.byref(s),p(T),len(T),w,h,p(o),p(d))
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
