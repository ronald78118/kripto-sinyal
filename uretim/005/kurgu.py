# 005 Ya yagmur hic durmasaydi? kurgu.py s 1,2,3 | k SN dosya | BAS SON cikti.mp4 (kare)
import sys,subprocess
from sahne import *
from PIL import ImageFont,ImageFilter
cv2.setNumThreads(1);SON=46.
CUT=(5.0,9.6,16.2,21.2,25.3,29.4,36.4,41.6)
_mm={}
def _m(k,f):
    if k not in _mm:_mm[k]=f()
    return _mm[k]
YG=(.82,.95,1.)
# 1 dev firtina hucresi, islak ova, fenerli tek insan
def c1(u,t):
    f1=zarf(u,.10)*.9+zarf(u,1.75)*1.+zarf(u,3.5)*.8;kur('ova',yon(80,12));hz=(.40,.50,.45)
    gokyuzu(t=t,hz=hz,zen=(.022,.036,.042),gaz=math.radians(80),gel=.02,gw=.38,g=(.70,.58,.34),cs=.5,con=.75,cur=.85,hk=6.5,rip=.5,mud=(.010,.020,.020),fl=tuple(np.array((.35,.42,.55))*f1),faz=math.radians(97),fel=.1,fw=.5)
    s=kam(yaw=90,foc=640,hor=1165+3*u,px=1000,py=900+1.1*u,key=yon(80,12),keyc=tuple(np.array((.22,.23,.19))*(1+2.2*f1)),amb=tuple(np.array((.085,.118,.118))*(1+1.4*f1)),sea=OV,soil=(.040,.060,.026),rock=(.05,.055,.045),wet=0,ext=6e-5,fog=.0016,fogh=14,t=t);s.pz=L.yuk(1000,900)+1.25
    deniz(t,3.,1.,1.);o,d=ciz(s)
    w,h=360,430;q=hucre(w,h,t=t*1.0+10,foc=640/3,hor=(1165+3*u)/3,dist=9.6-.05*u,cx=.1,base=1.12,sun=(-.45,.06,.89),sc=(.42,.37,.25),am=(.012,.020,.024),un=(.050,.068,.064),fl=tuple(np.array((.9,1.1,1.5))*f1),fp=(-.6,2.6,5.6))
    q=cv2.resize(cv2.GaussianBlur(q,(0,0),1.0),(W,h*3),interpolation=cv2.INTER_CUBIC).clip(0,30);al=q[...,3:].clip(0,1);m=(d[:h*3]>1e8)[...,None];dy=((s.hor-np.arange(h*3))/s.foc)[:,None,None].clip(0);T=np.exp(-.035/(dy+.035));T=T.astype(F);r=o[:h*3];n=r*(1-al*T)+q[...,:3]*T;r[:]=np.where(m,n,r)
    # hucrenin altinda yogun yagmur sutunu
    X=np.arange(W,dtype=F);hc=np.exp(-((X-610)/130)**4)[None,:]*np.clip((s.hor-np.arange(h*3))/8,0,1)[:,None]*np.clip((np.arange(h*3)-850)/170,0,1)[:,None];st=MAP(np.tile(X*1.1+t*4,(h*3,1)),np.tile((np.arange(h*3)*.10-t*30)[:,None],(1,W)))-KN.mean();hc=np.clip(hc*(.72+st*1.5),0,.85)[...,None]*m;r[:]=r*(1-hc)+hc*np.array((.07,.095,.095),F)*(1+f1)
    cakma(o,(395,830),(330,1163),4,zarf(u,.10)*1.1);cakma(o,(560,850),(470,1164),9,zarf(u,1.75)*1.2,w=2.);cakma(o,(250,850),(215,1163),13,zarf(u,3.5))
    x,y=1000+3.0,900+15.5;X,Y,f=dur(o,s,x,y,1.8,d,t=t,ph=None,seed=1,col=(.006,.009,.010),rim=.25,rc=(.35,.36,.28));hp=1.8*s.foc/f
    isik(o,X-.20*hp,Y-.36*hp,hp*.10,(1.5,.74,.26),1.6);yagmur(o,t,.85,.05,YG);return o,1.35
OV=-1.19
# 2 uzay: butunuyle bulutla kapli Dunya, gece yuzunde simsekler
_u={}
def doku():
    if 'e' in _u:return
    li=lambda a:(a.astype(F)/255)**2.2;rd=lambda f,g=1:cv2.imread(VERI+f,g);e=np.zeros((2048,4096,6),F);e[...,:3]=li(rd('earth_color_4096x2048.jpg'))[...,::-1];c=rd('earth_clouds_4096x2048.jpg',0).astype(F)/255
    a=np.roll(c,1370,1);b=np.roll(c[::-1],2600,1);k=np.roll(c[:,::-1],700,1);m=1-(1-.95*c)*(1-.75*a)*(1-.75*b)*(1-.6*k)
    # dev siklonlar: gercek bulut haritasini sarmal bukerek
    yy,xx=np.mgrid[0:2048,0:4096].astype(F);mx_,my_=xx.copy(),yy.copy();r=np.random.default_rng(11);goz=np.zeros((2048,4096),F)
    for X in range(140,4096,500):
        for Y,sg in((640,1),(1130,1),(1480,-1)):
            x0,y0,R=X+r.uniform(-170,170),Y+r.uniform(-90,90),r.uniform(120,235);dx=(mx_-x0+2048)%4096-2048;dy=my_-y0;q=np.sqrt(dx*dx+dy*dy)+1e-3;w=np.exp(-(q/R)**2);A_=sg*w*(2.7-1.2*np.log(q/R+.06));co,si=np.cos(A_),np.sin(A_);mx_=x0+dx*co-dy*si;my_=y0+dx*si+dy*co;dx=(xx-x0+2048)%4096-2048;q=np.hypot(dx,yy-y0);goz=np.maximum(goz,.42*np.exp(-(q/(R*.55))**2)-1.1*np.exp(-(q/(R*.055))**2))
    m=cv2.remap(m,(mx_%4096).astype(F),my_.clip(0,2047).astype(F),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);m=m+goz;lo=cv2.GaussianBlur(m,(0,0),60);y_=np.clip(.62+(m-lo)*1.15+(lo-lo.mean())*.8,0,1);e[...,4]=y_;m=np.clip(.80+.4*(y_-.3),.80,1);e[...,3]=m;_u['e']=np.ascontiguousarray(e);_u['m']=y_;L.doku(p(_u['e']),None,1,1)
    r=np.random.default_rng(3);_u['f']=[(r.uniform(0,4.6),int(r.uniform(0,4096)),int(r.normal(1000,330)),r.uniform(8,30),r.uniform(.4,1.6)) for _ in range(1500)]
def c2(u,t):
    doku();yildiz();nz=lambda v:v/np.linalg.norm(v);e=_u['e'];e[...,5]=0
    for t0,x,y,R,g in _u['f']:
        z=zarf(u,t0)
        if z>.02 and 200<y<1850:
            q=int(R*2.6);xs=np.arange(x-q,x+q)%4096;yy,xx=np.mgrid[-q:q,-q:q].astype(F);P0=np.exp(-(xx*xx+yy*yy)/(R*R));b=_u['m'][y-q:y+q][:,xs];e[y-q:y+q,xs,5]+=P0*z*g*np.clip(b*1.4-.15,.25,1)*1.35
    a=math.radians(20+1.0*u);P0=np.array([1.95*math.cos(a),1.95*math.sin(a),.35]);S=nz(np.array([math.cos(math.radians(122)),math.sin(math.radians(122)),.22]))
    fw=nz(-P0+np.array([0,0,.62]));up=nz(np.array([0,0,1.])-fw*fw[2]);rg=np.cross(fw,up);ro=math.radians(-24-.4*u);rg,up=rg*math.cos(ro)+up*math.sin(ro),up*math.cos(ro)-rg*math.sin(ro);foc=1080+7*u
    w,h=int(W*SS),int(H*SS);o=np.zeros((h,w,3),F);L.uzay(p(A(*P0)),p(A(*rg)),p(A(*up)),p(A(*fw)),p(A(*S)),foc*SS,.12+.003*u,w,h,.45,0,p(o));np.nan_to_num(o,copy=False,nan=0,posinf=20,neginf=0);o=cv2.resize(np.minimum(o,20),(W,H),interpolation=cv2.INTER_AREA)
    return o,.95
# 3 iki bucuk santim su: ayna gibi duzluk, semsiyeli yuruyen
def c3(u,t):
    gokyuzu(t=t,hz=(.60,.70,.70),zen=(.20,.27,.29),gaz=math.radians(92),gel=.10,gw=.42,g=(.40,.40,.33),cs=.55,con=.55,cur=.45,hk=3.2,rip=1.,mud=(.030,.040,.036),drift=.02)
    s=kam(yaw=90,foc=900,hor=1010-3*u,px=.10*u,py=.35*u,pz=1.05,mode=1,sea=0,ext=1.2e-4,fog=.004,fogh=12,amb=(.25,.31,.32),keyc=(0,0,0),t=t)
    deniz(t,1.25,.6,.55);o,d=ciz(s,ss=max(SS,1.25))
    for i,(x,y) in enumerate(((-26,118),(-23.5,121),(31,150),(-60,210),(22,190),(17,260))):dur(o,s,x,y-u*.6,1.75,z=0,yans=.5,t=t,ph=t*3.4+i*1.3,seed=i,acik=i%3!=2,col=(.05,.066,.07),rim=0,pusr=(.52,.61,.61))
    dur(o,s,.95-.02*u,9.6+.62*u,1.76,z=0,yans=.80,t=t,ph=t*4.0,seed=2,col=(.012,.017,.019),rim=0)
    yagmur(o,t,.62,.03,(.92,1,1.),taban=.02);return o,1.12
# 4 deniz goge yukseliyor: su hortumlari, minicik tekne
def tekne(h):
    q=4;S=int(h*3)*q;m=Image.new('L',(S,S),0);d=ImageDraw.Draw(m);u=h*q;cx=S/2;by=S*.7;Q=lambda x,y:(cx+x*u,by-y*u)
    d.polygon([Q(*v) for v in((-1.05,.34),(-.9,.02),(.85,.02),(1.2,.46),(.9,.40),(.6,.30),(-.5,.28))],fill=255);d.polygon([Q(*v) for v in((-.62,.28),(-.60,.74),(-.08,.74),(0,.28))],fill=255);d.rectangle([*Q(-.68,.80),*Q(-.02,.74)],fill=255)
    for a,b in(((-.34,.8),(-.34,1.45)),((.42,.3),(.42,1.25)),((.42,1.2),(1.15,.45)),((-.34,1.4),(.42,1.2)),((-.34,1.4),(-1.,.34))):d.line([Q(*a),Q(*b)],fill=255,width=max(2,int(u*(.035 if a[0]==b[0] else .014))))
    return np.array(m.resize((S//q,S//q),Image.LANCZOS)).astype(F)/255
def c4(u,t):
    f1=zarf(u,2.3)*.45;gokyuzu(t=t,hz=(.40,.52,.45),zen=(.030,.050,.052),gaz=math.radians(72),gel=.05,gw=.45,g=(.42,.50,.30),cs=.42,con=1.0,cur=.5,hk=6.5,mud=(.012,.034,.030),fl=tuple(np.array((.5,.6,.7))*f1),faz=math.radians(100),fel=.25,fw=.5,drift=.03)
    s=kam(yaw=90,foc=800,hor=1190+4*u,px=.9*u,pz=11+.5*math.sin(t*.9),mode=1,sea=0,ext=7e-5,fog=.0011,fogh=25,amb=(.12,.17,.165),keyc=(.10,.12,.09),key=yon(75,15),wet=1.,t=t);deniz(t,13.5,.9,1.15);o,d=ciz(s);hy=s.hor
    hortum(o,905-3*u,hy+3,395,17,t,(.12,.165,.165),(.30,.38,.34),1.3,-30,.80,3);hortum(o,130+1*u,hy+2,470,11,t,(.13,.175,.165),(.33,.41,.37),1.1,26,.72,5);hortum(o,470-6*u,hy+14,130,56,t,(.028,.046,.050),(.23,.30,.265),1.,64,.97,1)
    cakma(o,(760,560),(700,1190),21,f1*1.2,w=1.5)
    h=58;M=tekne(h);X,Y=770+7*u,hy+96+4*math.sin(t*1.3);n=M.shape[0];M=cv2.warpAffine(M,cv2.getRotationMatrix2D((n/2,n*.7),5*math.sin(t*1.1+.6),1),(n,n));yapis(o,s,M,X,Y,30,col=(.008,.012,.013),ay=.70);isik(o,X-.34*h,Y-.52*h,8,(1.6,.85,.32),1.2)
    bulut_alti(o,s,t,(.030,.048,.050));yagmur(o,t,.75,-.14,YG);return o,1.45
def bulut_alti(o,s,t,c): # hortumlarin ciktigi alcak bulut tavani
    n=620;yy=np.tile(np.arange(n,dtype=F)[:,None],(1,W));xx=np.tile(np.arange(W,dtype=F),(n,1));v=1/(1.08-yy/n*.86);a=MAP(xx*.5*(.6+.4/v)+t*9,v*170+t*6);b=MAP(xx*1.3+t*14,v*430+t*10);k=(a*.7+b*.3-.5)*2;e=np.clip((430+k*330+90*np.sin(xx/W*4+.6)-yy)/190,0,1);e=(e*e*(3-2*e))[...,None]*.96;l=np.clip(.75+k*1.5+yy/n*.7,.15,2.2)[...,None];o[:n]=o[:n]*(1-e)+e*l*np.array(c,F)*1.25
# 5 su altindaki sehir: kuleler arasinda kayiklar
def sehir():
    r=np.random.default_rng(12);B=[]
    for sg in(-1,1):
        y=-26
        while y>-1500:
            w=r.uniform(15,27);dp=r.uniform(16,30);h=r.uniform(55,150)*(1+.6*(y<-300))+130*(r.random()<.22);x=sg*(25+r.uniform(0,5)+dp);y-=w;B.append((x,y,dp,w,h,len(B)+3));r.random()<.5 and B.append((x,y,dp*.6,w*.6,h*1.12,len(B)+300));y-=w+r.uniform(4,15)
            B.append((x+sg*(dp+45),y+w,34,30,h*r.uniform(1.0,1.9)+40,len(B)+500))
    B.append((26,-1650,42,42,470,900));B.append((26,-1650,26,26,560,901));B.append((-48,-1800,36,36,390,905));return B
def kayikci(h,t,seed):
    q=3;S=int(h*3)*q;m=Image.new('L',(S,S),0);d=ImageDraw.Draw(m);u=h*q;cx=S/2;by=S*.66;Q=lambda x,y:(cx+x*u,by-y*u);b=.02*math.sin(t*1.3+seed);d.polygon([Q(*v) for v in((-.62,.36+b),(-.46,.02),(.46,.02),(.62,.36-b),(.40,.27),(-.40,.27))],fill=255);k=kisi(int(u*1.0),t,None,1);M=np.array(m);n=k.shape[0];x0=int(cx-n/2);y0=int(by-.14*u-n*.93);k=(k*255).astype(np.uint8);k=k[max(0,-y0):];M[max(0,y0):max(0,y0)+len(k),x0:x0+n]=np.maximum(M[max(0,y0):max(0,y0)+len(k),x0:x0+n],k);m=Image.fromarray(M);d=ImageDraw.Draw(m);sw=.06*math.sin(t*1.2+seed);d.line([Q(.10,.75),Q(.34+sw,1.55)],fill=255,width=int(u*.03));d.line([Q(.10,.75),Q(-.12-sw,.0)],fill=255,width=int(u*.03));return np.array(m.resize((S//q,S//q),Image.LANCZOS)).astype(F)/255
def c5(u,t):
    f1=zarf(u,1.2)*.5;gokyuzu(t=t,hz=(.34,.42,.42),zen=(.10,.14,.15),gaz=math.radians(-90),gel=.15,gw=.35,g=(.20,.21,.18),cs=.5,con=.6,cur=.3,hk=2.6,rip=.8,mud=(.045,.046,.034),fl=tuple(np.array((.5,.6,.7))*f1),faz=math.radians(-100),fel=.5,fw=.6)
    s=kam(yaw=-90-.4*u,foc=690,hor=1130+5*u,px=-1.5,py=-3.2*u,pz=5.2+.25*u,mode=1,sea=0,ext=2.2e-4,fog=.0030,fogh=26,amb=(.22,.28,.285),key=yon(-60,40),keyc=(.05,.06,.06),lit=.30,t=t);deniz(t,2.6,-1.5,.9);o,d=ciz(s,B=_m('B',sehir))
    pr=(.27,.33,.33)
    for i,(x,y,sd) in enumerate(((9,-120,2),(-12,-190,3),(4,-300,4),(-3.4,-33,1))):
        X,Y,f=izd(s,x+.25*u,y-1.1*u,0);h=1.75*s.foc/f;M=kayikci(h,t,sd);r=M[::-1].copy();n=len(r);dx=np.sin(np.arange(n)*.4+t*5)*1.6;r=np.stack([np.roll(r[j],int(dx[j])) for j in range(n)]);yapis(o,s,(cv2.GaussianBlur(r,(0,0),1+h*.006,sigmaY=1+h*.02)*.65).astype(F),X,Y,f,col=(.02,.026,.027),ay=.34,pusr=pr);yapis(o,s,M,X,Y,f,col=(.010,.014,.015),ay=.66,pusr=pr)
        lx,ly=X+.50*h,Y-.52*h;isik(o,lx,ly,max(2.5,h*.085),(1.7,.82,.28),1.4)
        yy=np.arange(int(Y+.1*h),min(H,int(Y+2.6*h)));g=np.exp(-(yy-Y)/(h*1.0))[:,None];xx=np.arange(W)[None];wb=np.sin(yy*.55+t*6)[:,None]*h*.035+np.sin(yy*.19-t*3)[:,None]*h*.05;o[yy]+=(.55*g*np.exp(-((xx-lx-wb)/(h*.10))**2))[...,None]*np.array((1.5,.72,.25),F)
    yagmur(o,t,.80,.04,YG,taban=.02);return o,1.6
# 6 daglar akiyor: her vadide sel
def c6(u,t):
    gokyuzu(t=t,hz=(.36,.45,.45),zen=(.13,.18,.19),gaz=math.radians(K6[3]),gel=.10,gw=.5,g=(.16,.17,.13),cs=.5,con=.6,cur=.5,hk=3,dere=1.,mud=(.17,.125,.075),drift=.02);key=yon(K6[3]+100,30);kur('yesil',key,.12);x,y,z,yw=K6
    s=kam(yaw=yw+.5*u,foc=980,hor=860+7*u,px=x,py=y,pz=z-2.*u,key=key,keyc=(.75,.78,.62),amb=(.165,.21,.205),soil=(.046,.064,.030),rock=(.075,.068,.056),sea=2,ext=1.1e-4,exth=1500,fog=.0011,fogh=260,t=t);deniz(t,3.);o,d=ciz(s)
    s0=kam(yaw=yw,foc=980,hor=860,px=x,py=y,pz=z);q=_m('t6',lambda:tepe(s0,K6X,12,160))
    for i,dx in enumerate((0,1.5,2.7)):dur(o,s,q[0]+dx*math.sin(math.radians(yw)),q[1]-dx*math.cos(math.radians(yw)),K6H,None,z=L.yuk(q[0]+dx*math.sin(math.radians(yw)),q[1]-dx*math.cos(math.radians(yw)))-.22,t=t,ph=None,seed=i+1,acik=i!=1,col=(.010,.014,.014),rim=0)
    yagmur(o,t,.70,.07,YG,taban=.015);return o,1.5
K6=(3373,3909,624,44);K6X=215;K6H=1.8
def tepe(s,X,z0,z1):
    la=(X-W/2)/s.foc;c,n=math.cos(s.yaw),math.sin(s.yaw);b=None
    for z in np.arange(z0,z1,1.):
        x,y=s.px+z*(c+n*la),s.py+z*(n-c*la);v=(L.yuk(x,y)-s.pz)/z
        if b is None or v>b[0]:b=(v,x,y)
    return b[1:]
# 7 Triyas ormani: sisin icinde katman katman agaclar, nehir
def orman(seed,yol,n,z0,z1,boy=(16,34)):
    r=np.random.default_rng(seed);T=[]
    while len(T)<n:
        z=math.exp(r.uniform(math.log(z0),math.log(z1)));x=r.uniform(-.75,.75)*z*1.15
        if abs(x-yol(z))<6+z*.05:continue
        k=r.random();tur='cam' if k<.42 else 'sivri' if k<.74 else 'egrelti';T.append((z,x,r.uniform(*boy)*(1 if tur!='egrelti' else .42),tur,int(r.integers(1,5)),bool(r.random()<.5)))
    return sorted(T,reverse=True)
def agaclar(o,s,T,px,pz,col,pusr,uz,dep=None,t=0,zmin=0,zmax=1e9,yans=0):
    for z,x,h,tur,sd,fl_ in T:
        z=z-(s.py)
        if z<4 or not zmin<=z<zmax:continue
        X=W/2+s.foc*(x-px)/z;Y=s.hor+s.foc*pz/z;hp=h*s.foc/z
        if X<-hp*.4 or X>W+hp*.4:continue
        Tq=math.exp(-z/uz)
        dik(o,X,Y+hp*.01,hp,tur,sd,col,pusr,Tq,fl_,t=t)
def c7(u,t):
    hz=(.44,.53,.44);gokyuzu(t=t,hz=hz,zen=(.15,.20,.18),gaz=math.radians(90),gel=.16,gw=.40,g=(.34,.36,.22),cs=.5,con=.5,cur=.4,hk=2.6,rip=1.,mud=(.040,.044,.026),drift=.02)
    s=kam(yaw=90,foc=900,hor=1190+2*u,px=.25*u,py=.75*u,pz=2.6,mode=1,sea=0,ext=2.2e-4,fog=.012,fogh=9,amb=(.18,.23,.19),keyc=(0,0,0),t=t);deniz(t,1.6,.5,.7);o,d=ciz(s);T=_m('or7',lambda:orman(5,lambda z:10*math.sin(z*.012),150,16,420));pr=np.array((.42,.50,.41));hy=int(s.hor)
    a=o[:hy+320].copy();agaclar(o,s,T,s.px,s.pz-.4,(.012,.020,.014),pr,120,t=t)
    # yansima: orman resmini su duzleminde ters cevir
    yz=np.arange(hy+2,H);src=np.clip(2*hy-yz+int(0),0,H-1);R=o[src].copy();j=yz-hy;dx=np.sin(j*.27+t*4)*2.*np.clip(j/200,.1,1)+np.sin(j*.083-t*2.2)*5*np.clip(j/300,.05,1);R=cv2.GaussianBlur(R,(0,0),1.5,sigmaY=9);mp=(np.tile(np.arange(W,dtype=F),(len(yz),1))+dx[:,None]).astype(F);R=cv2.remap(R,mp,np.tile(np.arange(len(yz),dtype=F)[:,None],(1,W)),1,borderMode=cv2.BORDER_REFLECT)
    al=np.interp(j,[0,120,500,730],[.86,.70,.42,.25])[:,None,None].astype(F);env_=np.interp(j,[0,730],[1,.8])[:,None,None];w0=o[yz].copy();skyl=cv2.GaussianBlur(w0,(0,0),25);det_=np.clip(w0/np.maximum(skyl,1e-3),.4,2.6);o[yz]=(w0*(1-al)+R*al*det_).astype(F)
    # agac dipleri suyun onunde kalsin: yakin olanlari yeniden ciz
    agaclar(o,s,T,s.px,s.pz-.4,(.012,.020,.014),pr,120,t=t,zmax=95)
    for i in range(3): # suruklenen sis
        q=MAP(np.tile(np.arange(W,dtype=F),(420,1))*.5+t*(14+9*i)+300*i,np.tile((np.arange(420,dtype=F)*1.2+i*250)[:,None],(1,W)));y0=hy-260+70*i;m=(np.clip((q-KN.mean()+.10)*1.9,0,.6)*np.sin(np.linspace(0,math.pi,420))[:,None])[...,None];o[y0:y0+420]=o[y0:y0+420]*(1-m)+m*pr.astype(F)
    yagmur(o,t,.75*(1-.55*sm(4.5,6.8,u)),.03,(.92,1,.9),taban=.02);return o,1.42
# 8 gok aciliyor: dinozorlar
def c8(u,t):
    ac=sm(-.5,3,u);gokyuzu(t=t,hz=(.52,.39,.23),zen=(.085,.12,.135),gaz=math.radians(97),gel=.13,gw=.24,g=(2.2*ac+.3,1.5*ac+.22,.62*ac+.1),cs=.45,con=.75,cur=0,hk=3.2,mud=(.045,.042,.024),drift=.015);key=yon(97,11)
    s=kam(yaw=90,foc=900,hor=1205+3*u,px=1.1*u,py=.2*u,pz=2.3,mode=1,sea=0,ext=1.2e-4,fog=.0016,fogh=14,amb=(.085,.10,.10),key=key,keyc=(2.6,1.85,.95),t=t);deniz(t,1.9,.5,.8);o,d=ciz(s);T=_m('or8',lambda:[q for q in orman(8,lambda z:-6,120,75,420) if q[0]>75]);pr=np.array((.50,.36,.20))
    agaclar(o,s,T,s.px,s.pz-.3,(.020,.026,.016),pr,210,t=t);hy=int(s.hor)
    yz=np.arange(hy+2,H);R=cv2.GaussianBlur(o[np.clip(2*hy-yz,0,H-1)],(0,0),1.5,sigmaY=10);j=yz-hy;w0=o[yz].copy();dt=np.clip(w0/np.maximum(cv2.GaussianBlur(w0,(0,0),25),1e-3),.4,2.6);al=np.interp(j,[0,90,400],[.8,.55,.0])[:,None,None].astype(F);o[yz]=w0*(1-al)+R*al*dt
    d[:]=np.where(np.arange(H)>s.hor+.5,s.foc*s.pz/np.maximum(np.arange(H)-s.hor,.5),1e9)[:,None]
    for x,y,ce,ph,yn in((-22,118,1.0,1.,.05),(-46,132,.82,2.6,.0),(27,150,.95,4.,.08)):canli(o,d,s,sauropod(t*1.15+ph,1,.5,t,ce),x+.75*u,y,-.25,yn,.55*ce,1.5*ce,yans=.45,t=t,ss_=1.0)
    canli(o,d,s,sauropod(t*1.15,1,.5,t,1.45),-3.4+.75*u,37,-.75,.10,.45,1.7,alb=(.11,.095,.07),sig=.5,yans=.6,t=t,ss_=1.25)
    for x,y,ph in((4.6,23,0.),(7.0,26,1.7)):canli(o,d,s,teropod(t*5+ph,t,1.25),x+1.0*u,y,-.06,.06,.14,.42,alb=(.09,.065,.045),sig=.4,yans=.65,t=t,ss_=1.25)
    isinlar(o,W/2-s.foc*math.tan(math.radians(7)),s.hor-s.foc*.13,t,.32*ac,(1.,.70,.38));yagmur(o,t,.42*(1-sm(.3,3.2,u)),.03,(1,.86,.6),taban=.01);return o,1.15
def isinlar(o,X,Y,t,g,c): # bulut araligindan inen isik huzmeleri: parlak alanlari gunesten disari dogru yay
    q=cv2.resize(np.clip(o.mean(2)-.9,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);a=q.copy();b=q;k=1.;cx,cy=X/4,Y/4
    for i in range(6):
        k=1+.035*2**i;M=np.array([[1/k,0,cx-cx/k],[0,1/k,cy-cy/k]],F);b=.5*(b+cv2.warpAffine(b,M,(W//4,H//4),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP))
    o+=(cv2.resize(cv2.GaussianBlur(b,(0,0),1.5),(W,H))*g)[...,None]*np.array(c,F)
# 9 tek huzme: karanlik denizde, kayanin ucunda biri
def c9(u,t):
    gokyuzu(t=t,hz=(.20,.27,.28),zen=(.040,.060,.070),gaz=math.radians(86),gel=.012,gw=.085,g=(1.5,1.25,.75),cs=.5,con=1.1,cur=.5,hk=3.6,mud=(.006,.018,.018),drift=.02)
    kur('yesil',yon(86,30),.12);s=kam(yaw=90,foc=950+5*u,hor=1075+3*u,px=0,py=.4*u,pz=9.,mode=1,sea=0,ext=6e-5,fog=.0009,fogh=30,amb=(.075,.105,.112),keyc=(0,0,0),wet=.5,t=t);deniz(t,8.5,1.2,1.);o,d=ciz(s);hy=s.hor;X0=W/2+s.foc*math.tan(math.radians(4))
    yy,xx=np.mgrid[0:int(hy)+260,0:W].astype(F);v=(hy-yy)/760.;cx=X0+95*v;w=70+85*np.clip(1-v,0,1.3);st=MAP((xx-cx)/w*42+600,v*26+t*3+300)-KN.mean();b=np.exp(-((xx-cx)/w)**2*1.6)*(.62+st*2.0)*np.clip((1.1-v)*1.3,0,1)*np.interp(yy,[0,hy-60,hy,hy+1],[1,.9,.55,0]);o[:len(yy)]+=b.clip(0)[...,None]*np.array((.30,.255,.165),F)*(.9+.1*math.sin(t*.7))
    r=np.exp(-((yy-hy-15)/9)**2-((xx-X0)/170)**2)*np.clip(o[:len(yy)].mean(2)*3,0,2);o[:len(yy)]+=r[...,None]*np.array((.9,.75,.45),F)
    kaya(o,s,t);yagmur(o,t,.80,.05,YG);return o,1.95
def kaya(o,s,t): # on planda kaya burnu (hacimli) + iki insan
    k=np.array([(-14,16,-4,7.4,-6,21,-3,6.8),(-6,21,-3,6.8,2.2,25,-3.4,6.2),(2.2,25,-3.4,6.2,5.8,27,-3.2,4.6),(-9,13,-7,7,3,17,-8,6.5)],F);d=np.full((H,W),1e9,F);s.pz-=0;s.keyc=(fl*3)(.35,.30,.19);s.key=(fl*3)(*yon(80,14));L.canli(C.byref(s),p(k),4,2.2,9.,p(A(.055,.060,.058)),.55,W,H,p(o),p(d));s.py-=0
    for i,(x,y) in enumerate(((3.6,25.6),(4.9,26.2))):
        f=(y-s.py);X=W/2+s.foc*(x-s.px)/f;q=np.where(d[:,int(X)]<1e8)[0];Y=float(q[0])+3 if len(q) else s.hor;h=(1.8 if i==0 else 1.2)*s.foc/f;M=sem(h,t,None,1+i,acik=i==0);yapis(o,s,M,X,Y,f,col=(.007,.010,.011),rim=.5,rc=(.6,.5,.3))
SH_=(c1,c2,c3,c4,c5,c6,c7,c8,c9)
# ---- yazi
FD='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(z,w):f=ImageFont.truetype(FD,z);f.set_variation_by_axes([w]);return f
def text(l,z,w=600,tr=.06,col=(1,1,1)):
    f=font(z,w);ws=[f.getlength(c) for c in l];tw=sum(ws)+tr*z*(len(l)-1);A_=int(tw)+120;B=int(z*1.5)+90;m=Image.new('L',(A_,B),0);d=ImageDraw.Draw(m);x=60
    for c,a in zip(l,ws):d.text((x,B/2),c,font=f,fill=255,anchor='lm');x+=a+tr*z
    t=np.array(m).astype(F)/255;s=np.array(m.filter(ImageFilter.GaussianBlur(16))).astype(F)/255;s2=np.array(m.filter(ImageFilter.GaussianBlur(3))).astype(F)/255;assert tw<=930,(l,tw);return t,np.clip(s*.95+s2*.45,0,.75),np.array(col,F)*255
WH=(1,.985,.95);AM=(1,.80,.52);BU=(.70,.87,1)
S_=lambda a,b,l1,l2,c=BU,z=56:(a,b,[(l1,z,600,.02,WH),(l2,z,600,.02,c)])
CAP=[(-1,4.7,[('YA YAĞMUR',66,500,.26,WH),('HİÇ DURMASAYDI?',84,800,.03,WH)]),S_(5.2,7.8,'Bulutlar, bütün','gezegeni sarardı'),S_(8.0,9.5,'Güneş’i','unuturduk',AM),S_(9.9,12.4,'Oysa gökteki bütün su','bir anda yağsa…'),(12.6,16.0,[('YALNIZCA',54,500,.30,WH),('2,5 CM',128,800,.03,AM)]),S_(16.6,21.0,'Yağmur sürsün diye, denizler','durmadan göğe yükselirdi',BU,50),S_(21.8,24.9,'Sokaklar,','ırmak olurdu',AM),S_(26.0,29.1,'Dağlar,','çamur olup akardı',AM),(29.8,32.5,[('233 MİLYON',88,800,.05,AM),('YIL ÖNCE',58,500,.30,WH)]),S_(32.8,36.2,'Yağmurlu çağ, bir milyon','yıldan uzun sürdü'),S_(37.0,41.3,'Gök açıldığında, sahnede','dinozorlar vardı',AM),(42.2,45.6,[('GÜNEŞ’İ GÖRMEDEN',56,500,.12,WH),('YAŞAYABİLİR MİYDİN?',68,800,.03,WH)])]
CS=[(a,b,[text(l,z,w,tr,c) for l,z,w,tr,c in Ls],[q[1] for q in Ls]) for a,b,Ls in CAP];TAG=text('KURGU SENARYO',22,600,.22,WH)
def put(im,s,cx,cy,k):
    t,sh,c=s;h,w=t.shape;x=int(round(cx-w/2));y=int(round(cy-h/2));x0,x1=max(0,x),min(W,x+w);r=im[y:y+h,x0:x1];a=(sh[:,x0-x:x1-x]*k)[...,None];r*=1-a;a=(t[:,x0-x:x1-x]*k)[...,None];r*=1-a;r+=c*a
yy_,xx_=np.mgrid[0:H,0:W].astype(F);VG=(1-.36*np.clip((((xx_-W/2)/W*1.25)**2+((yy_-H*.48)/H*1.15)**2)*1.9,0,1))[...,None]
def grade(o,ex,i,uz=False):
    o=np.maximum(o*ex,0);b=cv2.resize(np.maximum(o-.8,0),(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),5)*.35+cv2.GaussianBlur(b,(0,0),26)*.40;o=o+cv2.resize(b,(W,H))*np.array([.30,.24,.20],F)
    c=aces(o*VG);l=(c@np.array([.25,.62,.13],F))[...,None];c=l+(c-l)*(.92 if uz else .80);d=1-l;c=c+np.array([-.016,.004,.012],F)*d*d;c=np.clip(c,0,1);c=c*(1-.10)+.10*(c*c*(3-2*c))
    r=np.random.default_rng(i);n=cv2.resize(r.normal(0,1,(H*2//3,W*2//3)).astype(F),(W,H))[...,None];return np.clip(c*255+n*(2.2+6.*l*(1-l)),0,255).astype(F)
def frame(i):
    t=i/30;j=sum(t>=c-1e-6 for c in CUT);a=(0,)+CUT;im,ex=SH_[j](t-a[j],t);k=1.
    if j in(6,7):k=sm(-.05,.45,t-a[j])
    if t>45.35:k*=1-sm(45.35,45.95,t)
    im=grade(np.nan_to_num(im,nan=0,posinf=20,neginf=0),ex*k,i,j==1);put(im,(TAG[0]*0,TAG[1],TAG[2]),540,1612,.8);put(im,TAG,540,1612,.95)
    for a_,e,Ls,Z in CS:
        if a_<=t<e:
            lh=[z*1.32 for z in Z];y=1420-sum(lh)/2
            for m,(s,q) in enumerate(zip(Ls,lh)):g=(sm(a_+m*.35,a_+m*.35+.5,t) if a_>=0 else 1)*(1-sm(e-.25,e,t));put(im,s,540,y+q/2,g);y+=q
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='s':
        a=[cv2.resize(frame(int(float(x)*30)),(540,960),interpolation=3) for x in sys.argv[2].split(',')];n=(len(a)+1)//2 if len(a)>4 else len(a);a+=[a[-1]*0]*(-len(a)%n);cv2.imwrite(sys.argv[3] if len(sys.argv)>3 else '/home/claude/w/f.jpg',np.vstack([np.hstack(a[q:q+n]) for q in range(0,len(a),n)])[...,::-1])
    elif sys.argv[1]=='k':cv2.imwrite(sys.argv[3],frame(int(float(sys.argv[2])*30))[...,::-1])
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        P_=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 20 -maxrate 9M -bufsize 14M -preset veryfast -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {o}.tmp.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):P_.stdin.write(frame(i).tobytes())
        P_.stdin.close();r=P_.wait();r or os.rename(o+'.tmp.mp4',o);sys.exit(r)
