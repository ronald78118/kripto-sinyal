# 003 sinematik kurgu. kurgu.py s 1,2,3 (onizleme) | k SN dosya | BAS SON cikti.mp4 (kare)
import sys,os,subprocess,math,numpy as np,cv2
os.environ.setdefault('VERI','/home/claude/v/');os.environ.setdefault('NASA','/home/claude/nasa/Images and Textures/')
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../002'))
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import gezegen as G
from gezegen import sm,geo,samp,pad,lin,rd,nrm,V,F,W,H
from cl import *
cv2.setNumThreads(1);SS=float(os.environ.get('SS','1.5'));SON=46.
CUT=(5.2,10.05,13.5,18.6,21.45,25.1,31.3,34.9,41.6)
L.kur(5,58.);L.hacim();_b=[None]
def bake(S,soft=.03):
    if _b[0]!=S:L.pisir(*S,soft);_b[0]=S
def dn(s,B=None,g=.8,ss=None):
    q=ss or SS;w,h=int(W*q),int(H*q);s.foc*=q;s.hor*=q;o,d=draw(s,w,h,B,g);s.foc/=q;s.hor/=q
    return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA),cv2.resize(d,(W,H),interpolation=cv2.INTER_NEAREST)
def prj(s,x,y,z):
    c,n=math.cos(s.yaw),math.sin(s.yaw);a,b=x-s.px,y-s.py;f=a*c+b*n;return W/2+s.foc*(-n*a+c*b)/f,s.hor-s.foc*(z-s.pz)/f,f
def robe(h,ph,t,wind=1,seed=0,staff=False,walk=True):
    q=4 if h<260 else 2;S=int(h*1.5)*q;m=Image.new('L',(S,S),0);d=ImageDraw.Draw(m);u=h*q;cx=S/2;by=S*.93
    bob=.012*abs(math.sin(ph)) if walk else 0;P=lambda x,y:(cx+x*u*(wind if wind else 1),by-(y+bob)*u)
    st=math.sin(ph) if walk else .35
    for sg in(1,-1):
        fx=sg*st*.10;d.line([P(.0,.30),P(fx*.6,.14),P(fx,.0+max(0,-sg*math.cos(ph))*.03*walk)],fill=255,width=max(1,int(u*.055)),joint='curve');d.ellipse([P(fx-.03,.03)[0],P(0,.03)[1],P(fx+.05,0)[0],P(0,-.005)[1]] if wind>0 else [P(fx+.05,.03)[0],P(0,.03)[1],P(fx-.03,0)[0],P(0,-.005)[1]],fill=255)
    fl=lambda k,a:a*math.sin(t*5.2+k*1.7+seed)+a*.6*math.sin(t*8.3+k*2.9+seed*2)
    pts=[(-.035,.965),(-.075,.92),(-.075,.86),(-.115,.80),(-.135,.66),(-.13,.45),(-.135,.25),(-.12+fl(0,.008),.12)]
    pts+=[(-.05+fl(1,.01),.10+fl(1,.008)),(.05,.115+fl(2,.012)),(.16+fl(2,.015),.10+fl(3,.018)),(.27+fl(3,.022),.15+fl(4,.022)),(.33+fl(4,.03),.21+fl(5,.03)),(.25+fl(5,.02),.31),(.18,.45),(.14,.64),(.12,.79),(.085,.86),(.09,.92),(.05,.97),(.0,.99)]
    n=len(pts);sp=[]
    for i in range(n):
        a,b,c,e=(np.array(pts[(i+k)%n]) for k in(-1,0,1,2))
        for z in(0,.25,.5,.75):sp.append(tuple(.5*((2*b)+(c-a)*z+(2*a-5*b+4*c-e)*z*z+(3*b-a-3*c+e)*z**3)))
    d.polygon([P(*p_) for p_ in sp],fill=255)
    sc=[(.03,.86)]+[(.03+.075*i,.85-.018*i+fl(i*.8,.006*i)) for i in range(1,6)];d.line([P(*p_) for p_ in sc],fill=255,width=max(1,int(u*.045)),joint='curve')
    if staff:d.line([P(-.21,.0),P(-.17,1.12)],fill=255,width=max(1,int(u*.018)));d.line([P(-.09,.66),P(-.18,.70)],fill=255,width=max(1,int(u*.045)))
    return np.array(m.resize((S//q,S//q),Image.LANCZOS)).astype(F)/255
def adam(im,s,x,y,hm,ph,t,wind=1,seed=0,staff=False,walk=True,col=(.035,.022,.016),rim=0.,golge=0.,hz=.9,sink=.04):
    g=L.yuk(x,y);X,Y,f=prj(s,x,y,g-sink)
    if golge>0:
        l=math.hypot(s.sx,s.sy);n=int(hm/s.sz*l/.35);A=[]
        for i in range(n+1):
            r=i*.35;gx_,gy_=x-s.sx/l*r,y-s.sy/l*r;a,b,ff=prj(s,gx_,gy_,L.yuk(gx_,gy_)+.03);A.append((a,b,s.foc*.30/ff*(1 if r<hm/s.sz*l*.8 else .5)))
        m=np.zeros((H,W),np.uint8)
        for a,b in zip(A,A[1:]):cv2.line(m,(int(a[0]*8),int(a[1]*8)),(int(b[0]*8),int(b[1]*8)),255,max(1,int(a[2]*1.5)),cv2.LINE_AA,3)
        m=cv2.GaussianBlur(m,(0,0),.8).astype(F)[...,None]/255*golge;im[:]=im*(1-m)+im*m*np.array([.16,.2,.28],F)
    h=hm*s.foc/f;m=robe(h,ph,t,wind,seed,staff,walk);n=m.shape[0];x0=int(round(X-n/2));y0=int(round(Y-n*.93));a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+n),min(H,y0+n)
    if a1<=a0 or b1<=b0:return
    M=m[b0-y0:b1-y0,a0-x0:a1-x0];T=math.exp(-f*s.dust*1.1);c=np.array(col,F)*T+np.array(list(s.hz),F)*(1-T)*hz
    C=np.broadcast_to(c,M.shape+(3,)).copy()
    if rim:e=np.clip(M-cv2.GaussianBlur(np.roll(M,int(max(1,h*.02))*(1 if rim>0 else -1),1),(0,0),max(.6,h*.012)),0,1);C+=e[...,None]*np.array(list(s.sun),F)*abs(rim)
    im[b0:b1,a0:a1]=im[b0:b1,a0:a1]*(1-M[...,None])+C*M[...,None]
# ---- cekimler (dogrusal isik doner)
GUN=dict(sun=(3.4,1.75,.66),sky=(.085,.09,.125),hz=(.34,.19,.10),hs=(1.0,.50,.17),zen=(.13,.105,.11),alb=(.48,.32,.20),dust=.0005,ruz=2.2,grit=1.,sr=.085)
YAN=dict(sun=(3.3,2.0,1.02),sky=(.095,.105,.145),hz=(.36,.245,.155),hs=(1.2,.68,.30),zen=(.145,.14,.155),alb=(.50,.335,.205),dust=.00042,ruz=2.6,grit=1.,sr=0.)
def yer(s,X,Y):
    la=(X-W/2)/s.foc;sl=(s.hor-Y)/s.foc;c,n=math.cos(s.yaw),math.sin(s.yaw);z=2.
    while z<3000:
        x,y=s.px+z*(c-n*la),s.py+z*(n+c*la)
        if s.pz+sl*z<=L.yuk(x,y):break
        z+=.1+z*.001
    return x,y
def cam(x,y,z,yaw,foc,hor,S,t,**k):return scene(px=x,py=y,pz=z,yaw=math.radians(yaw),foc=foc,hor=hor,sx=S[0],sy=S[1],sz=S[2],t=t+3,**k)
def c1(u,t):
    S=sundir(0,5.6);bake(S);yw=-3.2;d=330-5*u;x,y=372-d*math.cos(math.radians(yw)),104-d*math.sin(math.radians(yw));s=cam(x,y,70.2+.15*u,yw,3000,1270,S,t,**{**GUN,'sr':.088});o,_=dn(s)
    r=RID1(u);adam(o,s,r[0],r[1],5.0,t*4.6,t,1,1,True);return o,.80
def ridge(s,lat0,zmax):  # ekranda verilen sutunda ilk ufuk sirtinin dunya konumu
    c,n=math.cos(s.yaw),math.sin(s.yaw);best=None
    for z in np.arange(20,zmax,1.):
        X,Y=s.px+c*z-n*lat0*z,s.py+n*z+c*lat0*z;v=(L.yuk(X,Y)-s.pz)/z
        if best is None or v>best[0]:best=(v,X,Y)
    return best[1:]
def RID1(u):
    s=cam(372-330*math.cos(math.radians(-3.2)),104-330*math.sin(math.radians(-3.2)),70.2,-3.2,3000,1270,(1,0,.1),0,**GUN);return ridge(s,(-60+17*u)/3000,420)
def dunya(cx,cy,R,lat,lon,sun,k,cap=0.,st=None,ex=1.):
    e=G._e
    if 'd' not in e:G.earth(540,900,300,0,0,(0,0,1))
    if 'ds' not in e:
        w=cv2.resize(e['w'][:,:-2],(4096,2048));m=(w>.35).astype(np.uint8);ds=cv2.distanceTransform(m,cv2.DIST_L2,5);r=np.random.default_rng(7);f_=e['f'][:,:-2]
        e['ds']=pad((ds+f_*22*np.clip(ds/40,0,1)).astype(F));e['mk']=pad(cv2.GaussianBlur(m.astype(F),(0,0),1))
        q=cv2.GaussianBlur(sum(cv2.resize(r.normal(size=(64*2**i,128*2**i)).astype(F),(4096,2048),interpolation=cv2.INTER_CUBIC)*.6**i for i in range(6)),(0,0),.7);q/=q.std();e['q']=pad(q);pn=sum(cv2.resize(r.normal(size=(8*2**i,8*2**i)).astype(F),(1700,1700),interpolation=cv2.INTER_CUBIC)*.62**i for i in range(8));e['pn']=(pn/pn.std()).astype(F)
        h=(f_*.55+q*.30)*30*m;h=cv2.GaussianBlur(h,(0,0),1.2);e['bx']=pad(cv2.Sobel(h,5,1,0,scale=1/8));e['by']=pad(cv2.Sobel(h,5,0,1,scale=1/8))
    x,y,z,r,u,v=geo(cx,cy,R,lat,lon);S=nrm(sun);ins=np.clip((1-r)*R+.5,0,1)[...,None];s_=lambda n:samp(e[n],u,v)
    D=s_('d');C=s_('c');mk=s_('mk');ds=s_('ds');q=s_('q');f_=s_('f');wet=mk*np.clip((ds-k*620+8)/16,0,1)*(k<.995)
    ln=D.mean(2);k2=sm(.1,.8,k);sand=np.array([.42,.255,.135],F)*(.62+.9*np.clip(ln,0,.45)[...,None]*1.6+.05*q[...,None]);D=D*1.2*(1-k2)+sand*k2
    bas=np.array([.36,.225,.13],F)*(1+.16*f_+.10*q)[...,None];salt=np.clip(f_*.5+.0+(ds-k*620+60)/90,0,1)*np.clip(1.25-k,.10,1)*.75*(ds<k*620);bas=bas*(1-salt[...,None])+np.array([.62,.56,.48],F)*salt[...,None]
    D=D*(1-mk[...,None])+(np.array([.0025,.010,.024],F)*wet[...,None]+bas*(1-wet[...,None]))*mk[...,None]
    LL=np.clip(x*S[0]+y*S[1]+z*S[2],-1,1);dr=mk*(1-wet)
    bump=-(samp(e['tx'],u,v)*S[0]-samp(e['ty'],u,v)*S[1])*.06*(1-mk)-(samp(e['bx'],u,v)*S[0]-samp(e['by'],u,v)*S[1])*.16*dr
    df=np.clip(LL+bump*np.clip(LL*4,0,1),0,1.4);ca=np.clip(C*1.15-.04,0,1)**1.1*(1-.93*k2);td=np.clip(f_*.4+.1,0,1)*k2*.35
    if cap>0:
        la=(.5-v)*180;cr=np.clip(90-la,0,60);an=u*2*np.pi;h_,w_=e['pn'].shape;pn=cv2.remap(e['pn'],(w_/2+cr*np.cos(an)*13).astype(F),(h_/2+cr*np.sin(an)*13).astype(F),1);ic=np.clip((la-(75-9*cap)+pn*2.6)/1.3,0,1)[...,None];D=D*(1-ic)+np.array([.80,.86,.92],F)*(.80+.06*pn[...,None])*ic
    sun_=np.dstack([np.ones_like(LL),.50+.50*np.clip(LL*4,0,1),.26+.74*np.clip(LL*3,0,1)])
    lit=(D*df[...,None]*(1-ca[...,None])+ca[...,None]*np.clip(LL,0,1)[...,None]*.9)*sun_*2.0;lit=lit*(1-td[...,None])+td[...,None]*np.array([.50,.34,.20],F)*np.clip(LL,0,1)[...,None]*1.2
    hv=nrm(S+np.array([0,0,1]));sp=np.clip(x*hv[0]+y*hv[1]+z*hv[2],0,1);lit+=((sp**420*1.5+sp**70*.22)*wet*(1-ca))[...,None]*np.array([1,.86,.66],F)
    ac=np.array([.17,.40,.95],F)*(1-k2)+np.array([.62,.40,.24],F)*k2;hz=((1-np.clip(z,.02,1))**2.6+.05)[...,None];lit=lit*(1-.55*hz)+hz*ac*np.clip(LL*1.5+.12,0,1)[...,None]*1.1
    alt=np.clip((r-1)*R,0,None);Lr=np.clip((x*S[0]+y*S[1])/np.maximum(r,1e-3)*1.6+.35,0,1);gl=(np.exp(-alt/(R*.011))*.95+np.exp(-alt/(R*.04))*.18)[...,None]*ac*Lr[...,None]
    bg=G.stars() if st is None else st;return (lit*ins+(bg*.8+gl)*(1-ins))*ex
def c2(u,t):return dunya(540,960+4*u,700*(1+.03*u),18,22+2.2*u,(-.70,.34,.52),sm(.5,4.3,u)*1.0),.92
def c3(u,t):
    S=sundir(178,11);bake(S);yw=72+.9*u;s=cam(1023+1.2*u,1925+3.0*u,0,yw,1500,640,S,t,**{**YAN,'grit':1.25});s.pz=L.yuk(1023,1925)+15+.5*u;o,_=dn(s,g=1.);return o,.74
BN=None
def c4(u,t):
    global BN
    S=sundir(78,15);bake(S);x0,y0=1247,742;yw=96.
    if BN is None:
        r=np.random.default_rng(11);BN=[];c,n=math.cos(math.radians(yw)),math.sin(math.radians(yw))
        for z,l,a,b,h in((430,-95,17,15,215),(520,40,20,20,330),(600,-190,22,18,270),(640,130,16,24,240),(760,-40,24,20,400),(800,235,20,20,300),(900,-300,26,22,340),(980,80,22,26,300),(1080,-150,24,20,450),(1150,330,26,22,360),(1300,190,24,30,420),(1450,-420,30,26,380),(1500,-10,26,26,480)):
            x,y=x0+c*z-n*l,y0+n*z+c*l;g=L.yuk(x,y);k=float(r.integers(1,99));BN+=[(x,y,a,b,g+h*.52,k),(x+r.uniform(-3,3),y,a*.72,b*.75,g+h*(.60+.12*r.random()),k+1)]
            if r.random()<.5:BN.append((x-3,y+2,a*.3,b*.35,g+h*.80,k+2))
    s=cam(x0+1.5*u,y0+5*u,L.yuk(x0,y0)+17+2.2*u,yw,1500,900,S,t,**{**YAN,'dust':.0012,'grit':1.2,'sun':(3.3,1.95,.95),'hs':(1.25,.70,.30),'sr':0.});o,_=dn(s,BN,g=.9);return o,.76
_sk=[None]
def c5(u,t,night=False):
    S=sundir(178,20) if not night else sundir(182,24);bake(S)
    s=cam(1702,1194+.8*u,L.yuk(1702,1194)+13,99,1500,640,S,t,**({**YAN,'sun':(5.2,3.9,2.55),'hz':(.72,.60,.44),'zen':(.34,.36,.40),'sky':(.17,.18,.21),'dust':.0005,'grit':.8} if not night else {**YAN,'sun':(.36,.50,.80),'sky':(.020,.034,.066),'hz':(.032,.052,.088),'hs':(.02,.03,.05),'zen':(.006,.011,.026),'dust':.00030,'grit':.35,'frost':.85,'ruz':4.}))
    o,d=dn(s,g=.8 if not night else .35)
    if night:
        if _sk[0] is None:_sk[0]=G.stars(1500,650,1.5,20)
        a=(d>1e8)[...,None]*np.clip((640-np.arange(H))/420,0,1)[:,None,None].astype(F);o=o+cv2.warpAffine(_sk[0],np.array([[1,0,-1.2*u],[0,1,.6*u]],F),(W,H),borderMode=cv2.BORDER_REFLECT)*a*1.5
    for i in range(4):
        q=1194+44+i*5.2+u*1.0;x=CR5(q);adam(o,s,x+.5,q,1.85,t*5+i*1.9,t,1,i*2+1,i==0,col=(.10,.065,.045) if not night else (.012,.016,.026),rim=.10,golge=.8)
    return o,.62 if not night else 1.25
def CR5(y):
    x0=1702+(-(y-1194)*.12);return max((L.yuk(x0+a,y),x0+a) for a in np.arange(-22,22,.5))[1]
TOZ=sum(cv2.resize(np.random.default_rng(j).random((9*2**j,12*2**j)).astype(F),(2600,1920),interpolation=cv2.INTER_CUBIC)*.5**(j+1) for j in range(5))
def c6(u,t):
    S=sundir(205,17);bake(S);s=cam(2197,2168+2*u,L.yuk(2197,2168)+26,87,1500,980,S,t,**{**YAN,'hz':(.40,.265,.16),'dust':.0006,'grit':1.5});o,d=dn(s,g=1.1)
    w,h=W//2,H//2;f=np.zeros((h,w,4),F);D=np.array([-.85,.42,-.30],F);D/=np.linalg.norm(D);L.firtina(w,h,t-25,(1010+18*u)*1.0,s.hor/2+6,3.7-.20*u,.05*u,p(D),p(np.array([2.5,1.45,.75],F)),p(np.array([.15,.115,.10],F)),p(np.array([.52,.35,.22],F)),p(f))
    f=cv2.resize(cv2.GaussianBlur(f,(0,0),.6),(W,H),interpolation=cv2.INTER_CUBIC);m=(np.clip((d-1500)/1500,0,1))[...,None];lo=np.clip((np.arange(H)-s.hor+150)/170,0,1)[:,None,None].astype(F)*.55;f[...,:3]=f[...,:3]*(1-lo)+np.array([.40,.265,.16],F)*lo*f[...,3:];o=o*(1-m*f[...,3:])+f[...,:3]*m
    s0=cam(2197,2168,L.yuk(2197,2168)+26,87,1500,980,S,0,**YAN);A,B_=yer(s0,330,1262),yer(s0,700,1150)
    for i in range(4):f_=.62-i*.17+u*.045;adam(o,s,A[0]+(B_[0]-A[0])*f_,A[1]+(B_[1]-A[1])*f_,6.2,t*5+i*2.2,t,1,i*3+2,i==1,col=(.05,.033,.024),rim=-.10,golge=.7)
    k=sm(4.0,6.2,u)*.55;o=o*(1-k)+np.array([.42,.26,.14],F)*k*(.8+.4*cv2.warpAffine(TOZ,np.array([[1,0,-900+u*260],[0,1,-60*u]],F),(W,H),borderMode=cv2.BORDER_REFLECT))[...,None];return o,.80
def c7(u,t):return dunya(540,1180-8*u,820*(1+.012*u),66,40+3*u,(-.62,.50,.50),1.,cap=1.,st=G.stars(900,700,1.4,30)),.95
def c8(u,t):
    S=sundir(0,6.0);bake(S);yw=-2.9;d=345-3*u;x,y=687-d*math.cos(math.radians(yw)),384-d*math.sin(math.radians(yw));s=cam(x,y,82.8,yw,2700+25*u,1180,S,t,**{**GUN,'sr':.125,'sun':(3.4,1.45,.42),'hs':(1.1,.46,.13),'hz':(.33,.165,.08)});o,_=dn(s,g=1.)
    s0=cam(687-345*math.cos(math.radians(yw)),384-345*math.sin(math.radians(yw)),82.8,yw,2700,1180,S,0,**GUN)
    for i in range(6):
        a=(-330+i*88+[0,9,-6,12,3,-8][i]+20*u)/2700;r=ridge(s0,a,430);adam(o,s,r[0],r[1],4.6+.25*(i%3),t*4.8+i*1.7,t,1,i*2,i in(5,2))
    return o,.78
def c9(u,t):
    S=sundir(200,7);bake(S);x0,y0=2197,2168;s=cam(x0,y0+3*u,L.yuk(x0,y0)+34+1.4*u,87,1500,560,S,t,**{**YAN,'sun':(2.5,1.10,.50),'sky':(.085,.10,.17),'hz':(.27,.17,.16),'hs':(.8,.35,.2),'zen':(.055,.075,.13),'dust':.0004,'grit':.7,'ruz':2.4});o,_=dn(s,g=.7)
    im=o;s0=cam(x0,y0,L.yuk(x0,y0)+34,87,1500,560,S,0,**YAN);Q=np.array([yer(s0,*p_) for p_ in((330,1235),(450,1175),(530,1100),(500,1010),(430,900))]);sg=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];END=sg[-1]*.30
    def pr(q):
        w_=lambda v:np.array([np.interp(v,sg,Q[:,j]) for j in(0,1)]);return np.mean([w_(q+e) for e in np.linspace(-9,9,9)],0)
    for j in range(0,600):
        q=j*.62;w=END+u*1.3
        if q>w:break
        X,Y=pr(q);Y+=.18*(-1)**j;a,b,f=prj(s,X,Y,L.yuk(X,Y));r=max(1.,s.foc*.24/f)
        if 0<b<H-8 and 8<a<W-8:x1,y1=int(a),int(b);R=int(r*2)+2;yy,xx=np.mgrid[y1-R:y1+R+1,x1-R:x1+R+1];
        else:continue
        if y1-R<0 or y1+R+1>H or x1-R<0 or x1+R+1>W:continue
        m=np.exp(-(((xx-a)/r)**2+((yy-b)/(r*.55))**2))[...,None].astype(F)*.6;im[y1-R:y1+R+1,x1-R:x1+R+1]*=(1-m)
    X,Y=pr(END+u*1.3);adam(o,s,X,Y,6.0,t*5,t,1,4,True,col=(.05,.035,.035),rim=-.10,golge=.75);return o,1.0
# ---- eklenen iki sahne: kumdan cikan dev heykeller (kare no >= 3000; heykel.so gerekir)
class HK(C.Structure):_fields_=[(a,C.c_float) for a in 'x y z yaw tilt h seed hx'.split()]
HX,HY=1853,129
def hk(z,l,h,b,face,tilt,seed,hx,yw=76):
    a=math.radians(yw);x=HX+math.cos(a)*z-math.sin(a)*l;y=HY+math.sin(a)*z+math.cos(a)*l;return HK(x,y,L.yuk(x,y)-b*h,a+math.pi+face,tilt,h,seed,hx)
def hciz(s,hs,g=.8,ss=None):
    q=ss or SS;w,h=int(W*q),int(H*q);s.foc*=q;s.hor*=q;o,d=draw(s,w,h,None,g);A=(HK*len(hs))(*hs);L.heykel.argtypes=[C.POINTER(K),C.POINTER(HK),C.c_int,C.c_int,C.c_int,P,P];L.heykel(C.byref(s),A,len(hs),w,h,p(o),p(d));s.foc/=q;s.hor/=q
    return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA),cv2.resize(d,(W,H),interpolation=cv2.INTER_NEAREST)
HL=[(205,-16,165,.25,.22,.035,1,1.25),(385,92,165,.27,-.15,-.06,4,1.5),(600,-125,165,.22,.25,.03,9,1.3),(900,60,165,.2,0,.02,6,1.3)]
TUR=dict(sun=(3.3,1.80,.78),sky=(.085,.095,.13),hz=(.37,.215,.11),hs=(1.25,.62,.22),zen=(.15,.115,.11),alb=(.50,.32,.185),ruz=2.4,sr=0.)
def y1(u,t):
    S=sundir(172,16);bake(S);kl=1-sm(0,3.2,u);s=cam(HX+1.3*u,HY+4.2*u,L.yuk(HX,HY)+12+.7*u,76,1060,1150,S,t,**{**TUR,'dust':.0010+.0075*kl,'grit':1.3});o,_=hciz(s,[hk(*q) for q in HL],1.)
    s0=cam(HX,HY,L.yuk(HX,HY)+12,76,1060,1150,S,0,**TUR);A,B_=yer(s0,880,1400),yer(s0,790,1250)
    for i in range(3):f_=.95-i*.22+u*.05;adam(o,s,A[0]+(B_[0]-A[0])*f_,A[1]+(B_[1]-A[1])*f_,3.2,t*5+i*2,t,1,i*3+1,i==0,col=(.05,.033,.024),rim=.10,golge=.7)
    k=(1-sm(0,1.6,u))*.6;o=o*(1-k)+np.array([.42,.26,.14],F)*k*(.8+.4*cv2.warpAffine(TOZ,np.array([[1,0,-700+u*260],[0,1,-60*u]],F),(W,H),borderMode=cv2.BORDER_REFLECT))[...,None];return o,.95
def y2(u,t):
    S=sundir(186,24);bake(S);s=cam(HX+3-1.6*u,HY+2*u,L.yuk(HX,HY)+6,76,2000+30*u,1500+22*u,S,t,**{**TUR,'dust':.0011,'grit':1.2});o,_=hciz(s,[hk(190,2,165,.20,.34,.02,1,1.35),hk(620,-150,165,.2,.2,.03,9,1.3)],.8);return o,1.0
SH_=(c1,c2,c3,c4,c5,lambda u,t:c5(u,t,True),c6,c7,c8,c9)
# ---- yazi: genis aralikli ince buyuk harf
FD='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(z,w):f=ImageFont.truetype(FD,z);f.set_variation_by_axes([w]);return f
def text(l,z,w=600,tr=.06,col=(1,1,1)):
    f=font(z,w);ws=[f.getlength(c) for c in l];tw=sum(ws)+tr*z*(len(l)-1);A=int(tw)+120;B=int(z*1.5)+90;m=Image.new('L',(A,B),0);d=ImageDraw.Draw(m);x=60
    for c,a in zip(l,ws):d.text((x,B/2),c,font=f,fill=255,anchor='lm');x+=a+tr*z
    t=np.array(m).astype(F)/255;s=np.array(m.filter(ImageFilter.GaussianBlur(16))).astype(F)/255;s2=np.array(m.filter(ImageFilter.GaussianBlur(3))).astype(F)/255;assert tw<=930,(l,tw);return t,np.clip(s*.95+s2*.45,0,.75),np.array(col,F)*255
WH=(1,.985,.95);AM=(1,.78,.42)
CAP=[(-1,4.7,[('YA DÜNYA',66,500,.34,WH),('ÇÖL OLSAYDI?',100,800,.05,WH)]),
(5.6,9.9,[('Okyanuslar çekilir,',56,600,.02,WH),('mavi gezegen kuma dönerdi',56,600,.02,AM)]),(10.4,13.3,[('Yağmur, neredeyse',58,600,.02,WH),('unutulurdu',58,600,.02,AM)]),
(13.9,18.4,[('Şehirleri, yüzlerce metrelik',52,600,.02,WH),('kum dağları yutardı',58,600,.02,AM)]),(18.9,21.4,[('Gündüz, taş',60,600,.02,WH),('kavrulurdu',60,600,.02,AM)]),(21.8,24.9,[('Gece, aynı taş',60,600,.02,WH),('buz tutardı',60,600,.02,(.66,.84,1))]),
(25.4,28.5,[('Ve bir gün toz,',58,600,.02,WH),('bütün gezegeni örterdi',58,600,.02,AM)]),(28.7,31.2,[('Tıpkı Mars’ta',60,600,.02,WH),('olduğu gibi',60,600,.02,AM)]),
(31.6,34.7,[('Son sular,',60,600,.02,WH),('kutuplara sığınırdı',60,600,.02,(.66,.84,1))]),(35.2,38.0,[('Ama böyle bir dünya,',58,600,.02,WH),('kızgın bir Güneş’e',58,600,.02,AM)]),(38.1,41.4,[('bizimkinden daha uzun',58,600,.02,WH),('dayanırdı',58,600,.02,AM)]),
(42.0,45.6,[('SUYUN İZİNİ',62,500,.20,WH),('SÜRER MİYDİN?',84,800,.05,WH)])]
CS=[(a,b,[text(l,z,w,tr,c) for l,z,w,tr,c in Ls],[q[1] for q in Ls]) for a,b,Ls in CAP];TAG=text('KURGU SENARYO',22,600,.22,WH)
def put(im,s,cx,cy,k):
    t,sh,c=s;h,w=t.shape;x=int(round(cx-w/2));y=int(round(cy-h/2));x0,x1=max(0,x),min(W,x+w);r=im[y:y+h,x0:x1];a=(sh[:,x0-x:x1-x]*k)[...,None];r*=1-a;a=(t[:,x0-x:x1-x]*k)[...,None];r*=1-a;r+=c*a
yy,xx=np.mgrid[0:H,0:W].astype(F);VG=(1-.34*np.clip((((xx-W/2)/W*1.25)**2+((yy-H*.48)/H*1.15)**2)*1.9,0,1))[...,None]
def grade(o,ex,i):
    o=np.maximum(o*ex,0);b=cv2.resize(np.maximum(o-.75,0),(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),6)*.5+cv2.GaussianBlur(b,(0,0),28)*.55;o=o+cv2.resize(b,(W,H))*np.array([.34,.20,.10],F)
    c=aces(o*VG);l=(c@np.array([.25,.62,.13],F))[...,None];c=l+(c-l)*.80;d=1-l;c=c+np.array([-.012,.002,.020],F)*d*d;c=c*(1+.10*(c-.45))
    r=np.random.default_rng(i);n=cv2.resize(r.normal(0,1,(H*2//3,W*2//3)).astype(F),(W,H))[...,None];return np.clip(c*255+n*(2.2+3.*l*(1-l)*2),0,255).astype(F)
YCAP=[(31.8,37.1,[('Fırtına dindiğinde, kumun',54,600,.02,WH),('altından devler çıkardı',58,600,.02,AM)]),(37.7,41.3,[('Sümerlerin kadim tanrıları:',54,600,.02,WH),('ANUNNAKİLER',88,800,.08,AM)]),(41.5,44.9,[('Bazı metinlere göre gök tanrısı',50,600,.02,WH),('An’ın çocukları',60,600,.02,AM)])]
YS=[(a,b,[text(l,z,w,tr,c) for l,z,w,tr,c in Ls],[q[1] for q in Ls]) for a,b,Ls in YCAP]
def frame(i):
    yeni=i>=3000;t=(i-3000)/30+31.3 if yeni else i/30;j=sum(t>=c-1e-6 for c in CUT);a=(0,)+CUT;im,ex=(y1(t-31.3,t) if t<37.3-1e-6 else y2(t-37.3,t)) if yeni else SH_[j](t-a[j],t);k=1.
    if t<.0:k=0
    if j in(1,7) and not yeni:k*=sm(0,.35,t-a[j])
    if t>45.3 and not yeni:k*=1-sm(45.3,45.95,t)
    im=grade(im,ex*k,i);put(im,TAG,540,1612,.75)
    for a_,e,Ls,Z in (YS if yeni else CS):
        if a_<=t<e:
            lh=[z*1.32 for z in Z];y=1420-sum(lh)/2
            for m,(s,q) in enumerate(zip(Ls,lh)):g=(sm(a_+m*.35,a_+m*.35+.5,t) if a_>=0 else 1)*(1-sm(e-.25,e,t));put(im,s,540,y+q/2,g);y+=q
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='s':
        a=[cv2.resize(frame(int(float(x)*30)),(405,720),interpolation=3) for x in sys.argv[2].split(',')];n=(len(a)+1)//2 if len(a)>4 else len(a);a+=[a[-1]*0]*(-len(a)%n);cv2.imwrite('/home/claude/f.jpg',np.vstack([np.hstack(a[q:q+n]) for q in range(0,len(a),n)])[...,::-1])
    elif sys.argv[1]=='k':cv2.imwrite(sys.argv[3],frame(int(float(sys.argv[2])*30))[...,::-1])
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        P_=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 20 -maxrate 9M -bufsize 14M -preset veryfast -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {o}.tmp.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):P_.stdin.write(frame(i).tobytes())
        P_.stdin.close();r=P_.wait();r or os.rename(o+'.tmp.mp4',o);sys.exit(r)
