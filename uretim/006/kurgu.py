# 006 Ya butun volkanlar ayni anda patlasaydi? kurgu.py s 1,2,3 | k SN dosya | BAS SON cikti.mp4 (kare)
import sys,subprocess
from sahne import *
from PIL import ImageFont,ImageFilter
cv2.setNumThreads(1);SON=46.
CUT=(5.0,9.8,14.6,18.6,23.4,30.6,35.2,40.6)
_mm={}
def _m(k,f):
    if k not in _mm:_mm[k]=f()
    return _mm[k]
LV=np.array((1.,.33,.07),F)
def gokmaske(d):return (d>1e8).astype(F)
def tepeek(x0,y0,r,a): # kameranin onune kayalik tepe
    def fn(h,c):
        yy,xx=np.mgrid[0:N,0:N].astype(F);e=np.exp(-(((xx*c-x0)**2+(yy*c-y0)**2)/r/r));return h+a*e
    return fn
def ufuk(s,x,y): # ekranda arazinin en ust noktasi
    return izd(s,x,y,L.yuk(x,y))
# 1 kara dag, kor irmaklar, kul sutunu, tek insan
C1=1024*7.
def c1(u,t):
    f1=zarf(u,.55)+.8*zarf(u,2.05)+.9*zarf(u,3.6);x0,y0=C1+60,C1-5000;key=yon(200,9);kur('ates',key,.05,tepeek(x0,y0,75,46))
    gokyuzu(t=t,hz=(.26,.105,.045),zen=(.018,.013,.013),gaz=math.radians(90),gel=.05,gw=.50,g=(.85,.26,.06),cs=.5,con=.85,cur=.2,hk=4.2,drift=.02,lava=1.15,pl=(C1,C1,2900),pc=(5,1.4,.25),pr=420,fl=tuple(np.array((.16,.15,.22))*f1),faz=math.radians(96),fel=.7,fw=.5)
    s=kam(yaw=90,foc=900,hor=1215+3*u,px=x0+.10*u,py=y0-13+.22*u,key=key,keyc=(.55,.25,.12),amb=(.040,.027,.025),rock=(.050,.046,.045),soil=(.058,.052,.050),ext=5e-5,exth=1500,fog=2.2e-4,fogh=190,t=t);s.pz=L.yuk(x0,y0-13)+1.7+.20*u
    o,d=ciz(s);by=(2830-s.pz)/1000;m=gokmaske(d)
    duman(o,m,1,s,q=2.2,T=(.93,(.10,.05,.03)),t=t+20,cx=-.055,by=by-.05,dist=5.,r0=.19,k=.33,top=4.6,um=.55,wx=.035,v=.10,L=1.55,gain=3.4,dens=3.4,hg=.75,sun=(-.80,.12,-.58),sc=(.50,.235,.125),am=(.034,.027,.028),un=(2.1,.52,.09),fl=tuple(np.array((1.0,1.05,1.5))*f1),fp=((-.25,by+1.9,4.4) if u<1.6 else (.35,by+1.1,4.4) if u<3.1 else (-.1,by+2.6,4.2)))
    X0=W/2-1;Y0=s.hor-s.foc*by/5.
    cakma(o,(400,250),(500,520),4,zarf(u,.55)*.9,c=(.85,.86,1.15));cakma(o,(760,330),(590,610),9,zarf(u,2.05)*.9,c=(.85,.86,1.15));cakma(o,(330,120),(560,330),17,zarf(u,3.6)*.9,c=(.85,.86,1.15))
    fiskiye(o,t,X0,Y0+6,60,170,1.);kivilcim(o,t,120,60,1020,900,1350,yuks=700,hiz=.16,seed=3,g=.8,rz=130)
    adam(o,s,x0+1.6,y0+1.2,1.8,None,t=t,seed=1,col=(.004,.0035,.004),rim=.35,rc=(.8,.28,.08));kul(o,t,260,c=(.16,.11,.09),v=70,rz=40,g=.5,bok=8);return o,1.55
def fiskiye(o,t,X,Y,w,h,g,n=240,seed=2): # kraterden fiskiran lav
    r=np.random.default_rng(seed);a=np.zeros((H,W,3),F);q=8
    for i in range(n):
        f1,f2,f3,f4=r.random(4);l=1.5+.8*f4;u=(t/l+f2)%1.;vx=(f1-.5)*2*w*1.5;P_=lambda u:(X+(f1-.5)*w*.35+vx*u,Y-h*(.45+.75*f3)*4*u*(1-u)*(1-.5*abs(f1-.5)*2)+20*u*u);A_,B_=P_(max(0,u-.02)),P_(u);c=kor_(np.array(1.0-.55*u))*g*.55;cv2.line(a,tuple(int(z*q) for z in A_),tuple(int(z*q) for z in B_),tuple(float(z) for z in c),2,cv2.LINE_AA,3)
    o+=cv2.GaussianBlur(a,(0,0),1.1)+cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9),(W,H))*1.6
# 2 uyuyan dag: safak, karli zirve, ayna gol, kayik
C2=1024*8.
def yansi(o,s,t,al=((0,120,500,730),(.9,.8,.55,.35)),dal=1.,bul=9): # sakin suda arazinin yansimasi
    hy=int(s.hor);yz=np.arange(hy+2,H);R=o[np.clip(2*hy-yz,0,H-1)].copy();j=yz-hy;dx=dal*(np.sin(j*.27+t*3)*1.5*np.clip(j/200,.1,1)+np.sin(j*.083-t*1.7)*4*np.clip(j/300,.05,1));R=cv2.GaussianBlur(R,(0,0),1.2,sigmaY=bul);mp=(np.tile(np.arange(W,dtype=F),(len(yz),1))+dx[:,None]).astype(F);R=cv2.remap(R,mp,np.tile(np.arange(len(yz),dtype=F)[:,None],(1,W)),1,borderMode=cv2.BORDER_REFLECT)
    a=np.interp(j,*al)[:,None,None].astype(F);w0=o[yz].copy();dt=np.clip(w0/np.maximum(cv2.GaussianBlur(w0,(0,0),25),1e-3),.5,2.2);o[yz]=w0*(1-a)+R*a*dt*np.array((.86,.90,.96),F)
def kayik(h,t): # kurekli kayikta oturan insan (yandan)
    q=4;S=int(h*3.4)*q;m=Image.new('L',(S,S),0);d=ImageDraw.Draw(m);u=h*q;cx=S/2;by=S*.7;Q=lambda x,y:(cx+x*u,by-y*u)
    d.polygon([Q(x,y) for x,y in ((-1.35,.42),(-1.15,.12),(-.8,-.02),(.8,-.02),(1.15,.12),(1.35,.42),(.9,.27),(0,.22),(-.9,.27))],fill=255);b=.02*math.sin(t*1.1)
    d.polygon([Q(x,y) for x,y in egri([(-.20,.15),(-.21,.45),(-.17,.72+b),(-.06,.80+b),(.05,.76+b),(.10,.55),(.14,.3),(.12,.15)])],fill=255);d.ellipse([*Q(-.13,1.03+b),*Q(.07,.80+b)],fill=255);sw=.12*math.sin(t*1.1)
    d.line([Q(-.02,.68+b),Q(.22+sw,.50),Q(.34+sw,.46)],fill=255,width=int(u*.075),joint='curve');d.line([Q(.20+sw,.56),Q(.95-sw,.0)],fill=255,width=int(u*.028));return np.array(m.resize((S//q,S//q),Image.LANCZOS)).astype(F)/255
def c2(u,t):
    key=yon(188,9);kur('karli',key,.05);x0,y0=C2-150,C2-7000
    gokyuzu(t=t,hz=(.98,.60,.52),zen=(.17,.20,.40),gaz=math.radians(168),gel=.03,gw=.75,g=(.55,.24,.10),cs=.42,con=.42,cur=0,hk=3.0,drift=.012,mud=(.012,.020,.034),rip=0)
    s=kam(yaw=90,foc=1230-8*u,hor=1130,px=x0+3*u,py=y0,key=key,keyc=(2.0,1.02,.74),amb=(.26,.27,.46),rock=(.070,.060,.072),soil=(.075,.065,.07),snow=1.25,snh=900,sea=150,ext=3.2e-5,exth=1800,fog=9e-4,fogh=55,t=t);s.pz=150+2.6
    deniz(t,.9,.4,.25);o,d=ciz(s);sis(o,t,int(s.hor)-150,185,(.95,.62,.56),.75,10,1,.35);yansi(o,s,t)
    h=62;M=kayik(h,t);X,Y=335+9*u,s.hor+96;r=(cv2.GaussianBlur(M[::-1],(0,0),1.2,sigmaY=3)*.65).astype(F);yapis(o,s,r,X,Y,20,col=(.03,.026,.04),ay=.30);yapis(o,s,M,X,Y,20,col=(.016,.013,.020),ay=.70);return o,1.05

# 3 uzay: karanlik yuzde volkan kusaklari yaniyor
YAY=[[(-175,-38.5),(-176,-30),(-174,-20),(-172.5,-15)],[(175.6,-39.2),(177,-37.6)],[(167,-22),(168,-17),(167,-14),(160,-9),(155,-6.5),(151,-5),(145,-5)],[(95.5,5),(98.5,2.5),(101,-1.5),(104,-5),(107,-7),(111,-7.8),(115,-8.4),(119,-8.5),(123,-8.4)],[(125,2),(125,1),(127.5,1),(127.5,0)],[(125,7),(123.5,10),(123.7,13.2),(121,14.5),(120.5,15.2),(121.8,18.5)],[(130.7,31.5),(131,33),(137.5,35.5),(139,36.4),(140.5,39),(141,42.5),(144,43.5),(147,45),(151,47.5),(155,50.5),(157,52.5),(159,54.5),(161,56.5)],[(139.5,34),(140,31),(141.3,25),(144.5,20),(145.8,16)],[(177,52),(-178,51.7),(-172,52.5),(-165,54.5),(-158,57),(-153,59.5)],[(120,-9),(130,-7)],[(-155.5,19.4)],[(126.5,33.4)],[(110,19.9)],[(150,-5.3),(152,-4.3)]]
_u={}
def doku():
    if 'e' in _u:return
    li=lambda a:(a.astype(F)/255)**2.2;rd=lambda f,g=1:cv2.imread(VERI+f,g);e=np.zeros((2048,4096,6),F);e[...,:3]=li(rd('earth_color_4096x2048.jpg'))[...,::-1];e[...,3]=rd('earth_clouds_4096x2048.jpg',0).astype(F)/255;e[...,4]=1-cv2.resize(rd('specular_map_2048x1024.jpg',0).astype(F)/255,(4096,2048))*0-e[...,3]*.35
    e[...,4]=np.clip(e[...,4],0,1);_u['g']=cv2.resize(li(rd('earth_nightlights_2048x1024.jpg',0)),(4096,2048))*.30;r=np.random.default_rng(8);P_=[]
    for y in YAY:
        n=1 if len(y)==1 else int(sum(math.hypot((b[0]-a[0]+180)%360-180,b[1]-a[1]) for a,b in zip(y,y[1:]))/1.15)+1
        for j in range(n):
            f=(j+r.uniform(.2,.8))/n*(len(y)-1);i=min(int(f),max(0,len(y)-2));q=f-i;a=y[i];b=y[min(i+1,len(y)-1)];dl=(b[0]-a[0]+180)%360-180;P_.append((a[0]+dl*q+r.normal()*.35,a[1]+(b[1]-a[1])*q+r.normal()*.35,r.uniform(.45,1.),r.uniform(1.6,3.4)))
    _u['p']=[(o_,)+z for o_,z in zip(r.permutation(len(P_))/len(P_),P_)];_u['b']=e[...,3].copy();_u['a']=e[...,4].copy();_u['e']=np.ascontiguousarray(e);L.doku(p(_u['e']),None,1,1)
def c3(u,t):
    doku();yildiz();L.ecol(3.4,1.05,.20);nz=lambda v:v/np.linalg.norm(v);e=_u['e'];e[...,5]=_u['g'];e[...,3]=_u['b'];e[...,4]=_u['a']
    for o_,lo,la,g,R in _u['p']:
        z=u-.15-o_*2.6
        if z<=0:continue
        k=(min(1,z*3)*(1+1.4*math.exp(-z*4)))*(.86+.14*math.sin(t*9*g+lo));x=int((lo+180)%360/360*4096);y=int((90-la)/180*2048);q=34;xs=np.arange(x-q,x+q)%4096;yy,xx=np.mgrid[-q:q,-q:q].astype(F);d2=xx*xx+yy*yy
        e[y-q:y+q,xs,5]+=k*g*(np.exp(-d2/(R*R))*4.2+np.exp(-np.sqrt(d2)/4.2)*.26);w=min(1,z*.5);du=np.exp(-((xx-9*w)**2+(yy+4*w)**2)/(60+260*w))*.55*w;e[y-q:y+q,xs,3]=np.maximum(e[y-q:y+q,xs,3],du);e[y-q:y+q,xs,4]*=1-.75*np.clip(du*1.6,0,1);e[y-q:y+q,xs,5]+=du*k*.025
    a=math.radians(146-1.6*u);D_=2.62-.02*u;P0=np.array([D_*math.cos(a),D_*math.sin(a),.42]);S=nz(np.array([math.cos(math.radians(32)),math.sin(math.radians(32)),.18]));fw=nz(-P0+np.array([0,0,-.24]));up=nz(np.array([0,0,1.])-fw*fw[2]);rg=np.cross(fw,up);ro=math.radians(-12-.4*u);rg,up=rg*math.cos(ro)+up*math.sin(ro),up*math.cos(ro)-rg*math.sin(ro);foc=1010
    q=SS*1.0;w,h=int(W*q),int(H*q);o=np.zeros((h,w,3),F);L.uzay(p(A(*P0)),p(A(*rg)),p(A(*up)),p(A(*fw)),p(A(*S)),foc*q,.5,w,h,.16,0,p(o));np.nan_to_num(o,copy=False,nan=0,posinf=20,neginf=0);o=cv2.resize(np.minimum(o,20),(W,H),interpolation=cv2.INTER_AREA);return o,1.25
# 4 kul sutununun dibinde: simsekler
def c4(u,t):
    f1=zarf(u,.25);f2=zarf(u,1.45);f3_=zarf(u,2.75);ff=f1+f2+f3_;x0,y0=C1-700,C1-3000;key=yon(230,14);kur('ates',key,.05,tepeek(x0,y0,60,34))
    gokyuzu(t=t,hz=(.10,.085,.10),zen=(.020,.018,.026),gaz=math.radians(80),gel=.1,gw=.5,g=(.16,.06,.03),cs=.5,con=.9,cur=.2,hk=3.5,drift=.02,lava=1.,pl=(C1,C1,2900),pc=(2,.6,.1),pr=350,fl=tuple(np.array((.10,.085,.17))*ff),faz=math.radians(90),fel=.8,fw=.7)
    s=kam(yaw=77,foc=800-7*u,hor=1330+3*u,px=x0,py=y0-16,key=key,keyc=tuple(np.array((.10,.10,.15))*(1+4*ff)),amb=tuple(np.array((.030,.027,.036))*(1+2.2*ff)),rock=(.05,.047,.05),soil=(.055,.052,.055),ext=5e-5,exth=1500,fog=4e-4,fogh=220,t=t);s.pz=L.yuk(x0,y0-16)+1.7;o,d=ciz(s);by=(2800-s.pz)/1000;m=gokmaske(d)
    fp=((-.55,by+.9,2.0) if f1>=max(f2,f3_) else (.55,by+.35,2.1) if f2>=f3_ else (.0,by+1.5,2.0))
    duman(o,m,1,s,q=2.2,T=(.95,(.05,.04,.05)),t=t+44,cx=.05,by=by-.35,dist=3.05,r0=.42,k=.62,top=3.6,um=.3,wx=.06,v=.10,L=1.5,gain=4.2,dens=4.2,hg=.42,sun=(-.75,.45,-.48),sc=(.17,.15,.19),am=(.018,.016,.022),un=(1.3,.33,.06),fl=tuple(np.array((1.0,.92,1.6))*ff),fp=fp)
    cakma(o,(300,170),(420,760),31,f1*1.25,c=(.86,.80,1.2),w=2.);cakma(o,(860,300),(640,840),45,f2*1.2,c=(.86,.80,1.2),w=2.);cakma(o,(620,60),(430,640),52,f3_*1.3,c=(.86,.80,1.2),w=2.2);cakma(o,(180,520),(520,640),58,f3_*.8,c=(.86,.80,1.2),w=1.4)
    for i,(dx,dy,hm) in enumerate(((-2.6,2,1.8),(-1.7,2.6,1.72),(.2,1.4,1.84),(1.1,2.2,1.2))):adam(o,s,x0+dx+3.2,y0+dy,hm,None,t=t,seed=i*2+1,col=(.004,.004,.005),rim=.12+.6*ff,rc=(.30,.27,.42))
    kul(o,t,420,c=(.11,.10,.12),v=85,rz=60,g=.6,seed=7);return o,1.75
# 5 kul gokten kar gibi yagiyor: gomulmus yol, direkler, fenerli yolcu
def direk(o,s,x,y,z,hm,pr,k): # ahsap elektrik diregi
    X,Y,f=izd(s,x,y,z);h=hm*s.foc/f;T=math.exp(-f*k);c=np.array((.020,.019,.018),F)*T+np.array(pr,F)*(1-T);q=8;r=[]
    a=np.zeros((H,W),F);ln=lambda p0,p1,w:cv2.line(a,tuple(int(v*q) for v in p0),tuple(int(v*q) for v in p1),1.,max(1,int(round(w))),cv2.LINE_AA,3);eg=.02*h*math.sin(y);tp=(X+eg,Y-h);ln((X,Y+4),tp,h*.026)
    for yy,wd in((.93,.13),(.84,.10)):ln((X+eg*yy-wd*h,Y-h*yy),(X+eg*yy+wd*h,Y-h*yy+.01*h),h*.018);r+=[(X+eg*yy+i*wd*h*.92,Y-h*yy-.022*h) for i in(-1,1)];[ln((v[0],v[1]+.02*h),(v[0],v[1]-.005*h),h*.012) for v in r[-2:]]
    o[:]=o*(1-a[...,None])+c*a[...,None];return r,c
def tel(o,A_,B_,c,w):
    a=np.zeros((H,W),F);pv=None
    for i in range(25):
        z=i/24;P_=(A_[0]+(B_[0]-A_[0])*z,A_[1]+(B_[1]-A_[1])*z+4*z*(1-z)*abs(A_[1]-B_[1])*.13+4*z*(1-z)*6)
        if pv:cv2.line(a,(int(np.clip(pv[0],-3e3,3e3)*8),int(np.clip(pv[1],-3e3,3e3)*8)),(int(np.clip(P_[0],-3e3,3e3)*8),int(np.clip(P_[1],-3e3,3e3)*8)),w,1,cv2.LINE_AA,3)
        pv=P_
    a=a[...,None];o[:]=o*(1-a)+c*a
def izler(o,s,x,y,g=.75):
    for j in range(60):
        yy=y-.36*j;X,Y,f=izd(s,x+(.11 if j%2 else -.11)+.10*math.sin(yy*.35),yy,L.yuk(x,yy))
        if f<2.2:break
        rx=.075*s.foc/f;ry=max(1.,rx*s.pz*0+rx*1.75/f*2.2)
        a=np.zeros((H,W),F) if j==0 else a;cv2.ellipse(a,(int(X*8),int(Y*8)),(int(rx*8),int(ry*8)),0,0,360,.62,-1,cv2.LINE_AA,3)
    a=cv2.GaussianBlur(a,(0,0),1.2)[...,None];o*=1-a*g
def c5(u,t):
    pr=(.215,.190,.170);kur('ova',yon(80,20))
    gokyuzu(t=t,hz=pr,zen=(.055,.050,.050),gaz=math.radians(94),gel=.16,gw=.30,g=(.30,.15,.07),cs=.5,con=.6,cur=0,hk=2.4,drift=.02)
    s=kam(yaw=90,foc=950,hor=1010-2*u,px=2100-.12*u,py=1500+.55*u,key=yon(94,16),keyc=(.17,.10,.065),amb=(.150,.138,.130),rock=(.30,.29,.28),soil=(.33,.32,.31),ext=2.2e-4,fog=.0062,fogh=16,t=t);s.pz=L.yuk(2100,1500)+1.75;o,d=ciz(s);R=[]
    for j in range(9,-1,-1):
        y=1500+13+27*j;x=2100+6.2+.5*math.sin(j*1.7);r,c=direk(o,s,x,y,L.yuk(x,y)-.3,8.6,pr,.0085)
        if R:
            for A_,B_ in zip(R[-1],r):tel(o,A_,B_,c,.75)
        R.append(r)
    for j in range(4): # yakin direkten kadraj disina teller
        tel(o,R[-1][j],(R[-1][j][0]+900,R[-1][j][1]-760),np.array((.02,.019,.018),F),.9)
    x,y=2100-.75,1500+15+.62*u;izler(o,s,x,y) # ayak izleri + yolcu
    X,Y,f=adam(o,s,x,y,1.8,None,t=t,ph=t*3.6,seed=2,col=(.014,.012,.012),pusr=pr);hp=1.8*s.foc/f;isik(o,X+.21*hp,Y-.40*hp,hp*.085,(2.4,1.1,.36),1.6)
    yy,xx=np.mgrid[int(Y-60):int(Y+190),0:W].astype(F);g=np.exp(-((xx-X-25)/150)**2-((yy-Y-14)/42)**2);o[int(Y-60):int(Y+190)]*=1+g[...,None]*np.array((3.6,1.9,.75),F)
    sis(o,t,820,330,pr,.45,16,4,.4);kul(o,t,1500,c=(.40,.375,.35),v=105,rz=-22,g=.75,seed=11,boy=(1.1,3.6),bok=26);return o,1.12
# 6 kraterin icinde demir doven dev (Vulcanus)
CK=1024*.8;VUR=(1.15,3.05,4.95,6.75)
def cekic(u): # 0 kalkik .. 1 orste
    b=0.
    for v in VUR:
        if v-.20<=u<v:b=((u-v+.20)/.20)**2
        elif v<=u<v+1.5:b=max(b,1-sm(v+.16,v+1.45,u))
    return b
def ik(a,c,l1,l2,yon_): # iki kemikli kol
    a,c=np.array(a,float),np.array(c,float);d=c-a;D_=min(np.linalg.norm(d),(l1+l2)*.995);dn=d/(np.linalg.norm(d)+1e-6);k=(l1*l1-l2*l2+D_*D_)/(2*D_);h=math.sqrt(max(0,l1*l1-k*k));n=np.array(yon_,float);n-=dn*n.dot(dn);n/=np.linalg.norm(n);return a+dn*k+n*h,a+dn*D_
def dev(u,t):
    b=cekic(u);Q=[];z=lambda P_,R_:Q.extend((*P_[i],R_[i],*P_[i+1],R_[i+1]) for i in range(len(P_)-1));e=.05*b;n=.006*math.sin(t*1.3)
    ch=(.02-.03*b,-.03-e,.70+n-.02*b);z([(.0,.03,.36),(.01,.0,.47),(.015,-.01,.58),ch],[.115,.105,.112,.135]);sl=(ch[0]-.165,ch[1]-.01,.765+n+.015*b);sr=(ch[0]+.165,ch[1]-.01,.775+n+.03*(1-b)-.02*b)
    z([sl,(ch[0]-.08,ch[1],.79+n),(ch[0]+.08,ch[1],.79+n),sr],[.074,.088,.088,.076]);bs=(ch[0]-.01,ch[1]-.045,.925+n-.015*b);z([(ch[0],ch[1]-.01,.81+n),bs],[.058,.056]);z([(bs[0],bs[1]-.012,bs[2]+.02),(bs[0]-.004,bs[1]-.035,bs[2]-.035)],[.062,.046]);z([(bs[0],bs[1]-.040,bs[2]-.045),(bs[0]-.005,bs[1]-.055,bs[2]-.150)],[.056,.020]);z([(bs[0],bs[1]+.004,bs[2]+.045),(bs[0]+.004,bs[1]+.012,bs[2]+.135)],[.060,.016]);z([(bs[0],bs[1]-.055,bs[2]+.012),(bs[0],bs[1]-.074,bs[2]-.018)],[.010,.014])
    for sg in(-1,1):z([(sg*.07,.02,.36),(sg*.105,-.02,.18),(sg*.115,.03,-.06)],[.085,.066,.055])
    lh=(-.115,-.235,.475+n*.5);el,lh=ik(sl,lh,.175,.17,(-1,.3,-.35));z([sl,el,lh],[.060,.047,.034]);z([lh,(-.02,-.25,.475)],[.030,.010])
    u0=np.array((.27,.02,1.03));u1=np.array((.125,-.235,.585));m=np.array((.33,-.16,.86));rh=(1-b)**2*u0+2*b*(1-b)*m+b*b*u1;er,rh=ik(sr,rh,.175,.17,(1,.25,-.15));z([sr,er,rh],[.062,.049,.036]);ax=np.array((-.30,.0,.95))*(1-b)+np.array((-1.,-.10,-.10))*b;ax/=np.linalg.norm(ax);hd=rh+ax*.185;z([rh-ax*.05,hd],[.015,.015]);pr_=np.array((-.95,.1,-.30))*(1-b)+np.array((-.10,0,-1.))*b;pr_/=np.linalg.norm(pr_);yn=np.cross(ax,pr_);yn/=np.linalg.norm(yn)
    for i in(-1,0,1):
        for j in(-1,0,1):o_=ax*i*.030+yn*j*.030;z([hd-pr_*.080+o_,hd+pr_*.080+o_],[.024,.024])
    # ors: kayadan yukselen kutle
    O=[(-.02,-.25,.20,.15,-.02,-.25,.335,.085),(-.02,-.25,.33,.06,-.02,-.25,.40,.052)]+[(-.11,-.25+v,.435-w,.018,.10,-.25+v,.435-w,.018) for v in(-.03,0,.03) for w in(0,.03)]+[(-.20,-.25,.440,.008,-.11,-.25,.425,.030)]
    return np.array(Q,F),np.array(O,F)
def c6(u,t):
    kur('krater',yon(90,70),.1,tepeek(CK+14.4,CK-292,7.5,9.5));gl=1+.10*math.sin(t*2.1)+.06*math.sin(t*5.3);hit=sum(math.exp(-(u-v)*7) for v in VUR if u>=v);cam=(CK+22,CK-317)
    gokyuzu(t=t,hz=(.40*gl,.120*gl,.028*gl),zen=(.030,.013,.010),gaz=math.radians(90),gel=.0,gw=.4,g=(.5,.14,.03),cs=.5,con=.9,cur=0,hk=2.6,drift=.03,golet=1,lava=0,pl=(CK,CK+30,8),pc=(6.*gl,1.75*gl,.32*gl),pr=150)
    s=kam(yaw=93.5+.10*u,foc=1240+6*u,hor=770,px=cam[0]+.18*u,py=cam[1],key=yon(40,20),keyc=(4.2,1.45,.36),amb=(.045,.018,.012),rock=(.080,.066,.060),soil=(.085,.070,.062),ext=1.5e-4,exth=400,fog=.0021,fogh=60,sea=0,t=t);s.pz=L.yuk(*cam)+2.2;o,d=ciz(s)
    X=np.arange(W,dtype=F);Q,O=dev(u,t);S_=300.;gx,gy=CK+2,CK+10;gz=-.335*S_
    sis(o,t,300,900,(.95,.33,.085),.75,14,2,.42);
    canli(o,d,s,O*np.array([S_]*8,F),gx,gy,gz,0,2.5,20,alb=(.055,.046,.042),sig=.12,ss_=1.1,t=t);canli(o,d,s,Q*np.array([S_]*8,F),gx,gy,gz,0,.016*S_,30,alb=(.060,.045,.039),sig=.16,ss_=1.25,t=t)
    ox,oy,_=izd(s,gx-.02*S_,gy-.25*S_,.468*S_+gz);isik(o,ox-10,oy,15,np.array((1.6,.80,.28))*(.8+1.6*hit),1.3)
    for i,v in enumerate(VUR):patlama(o,u-v,ox,oy-4,n=170,seed=20+i,hiz=620,om=.95,yer=760)
    sis(o,t,int(s.hor)+330,230,(.75,.26,.07),.42,22,5,.5);kivilcim(o,t,170,40,1040,900,1350,yuks=950,hiz=.17,seed=6,g=.9,rz=70)
    for i,(dx,dy,hm) in enumerate(((14.0,-292.4,1.8),(13.0,-292.7,1.7))):adam(o,s,CK+dx,CK+dy,hm,None,t=t,seed=i+1,col=(.005,.003,.003),rim=.6,rc=(.9,.28,.06))
    return o,1.12+.16*hit
# 7 yazi gelmeyen kumsal: karli palmiyeler, soluk kizil gunes
def _palm(seed,h=1100):
    r=np.random.default_rng(seed);q=2;w=int(h*.9);m=np.zeros((h*q,w*q),np.uint8);Hh=h*q;X0=w*q*.5;eg=r.uniform(.10,.20)*(1 if seed%2 else -1);ln=lambda a,b,wd:cv2.line(m,(int(a[0]*8),int(a[1]*8)),(int(b[0]*8),int(b[1]*8)),255,max(1,int(round(wd))),cv2.LINE_AA,3);tx=lambda f:X0-eg*Hh*.5+eg*Hh*f**1.7;top=.72
    for i in range(80):f=i/80*top;ln((tx(f),Hh*(1-f)),(tx(f+.010),Hh*(1-f-.010)),Hh*(.021-.010*f/top+.012*max(0,1-f*14))*(1+.10*(i%2)))
    for i in range(38):
        z=-.35+(math.pi+.7)*(i+.5)/38+r.normal()*.07;L_=Hh*r.uniform(.24,.33);x,y=tx(top),Hh*(1-top);pv=(x,y);n=60;vx,vy=math.cos(z),math.sin(z)
        for j in range(n):
            s=(j+1)/n;nx=x+vx*L_*s*(1-.06*s);ny=y-vy*L_*s-L_*.10*math.sin(s*3)+L_*(.22+.42*abs(vx))*s**2.3;ln(pv,(nx,ny),Hh*.0036*(1-s*.75));dx,dy=nx-pv[0],ny-pv[1];dl=math.hypot(dx,dy)+1e-6;pv=(nx,ny);le=Hh*.046*math.sin(math.pi*min(1,.12+.86*s))**.7
            if j>3:
                for sg in(1,-1):ln((nx,ny),(nx+(-dy*sg*.55+dx*.75)/dl*le*.75+r.normal()*2,ny+(dx*sg*.55+dy*.75)/dl*le*.55+le*.62),1.7*q)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(F)/255
def palm(o,s,x,y,hm,seed,pr,k,t):
    m=_m(('pl',seed),lambda:_palm(seed));X,Y,f=izd(s,x,y,L.yuk(x,y)-.15);h=hm*s.foc/f;sc=h/m.shape[0]/.98;w=int(m.shape[1]*sc);hh=int(m.shape[0]*sc);mm=cv2.GaussianBlur(m,(0,0),.45/sc) if sc<.8 else m;sw=.006*math.sin(t*1.1+seed);M=np.array([[sc,-sw*sc*0-sw,sw*h],[0,sc,0]],F);q=cv2.warpAffine(mm,M,(w,hh),flags=cv2.INTER_LINEAR);n=max(2,int(round(h*.0052)));kr=np.clip(q-np.roll(q,n,0),0,1);kr[:n]=0;kr=np.maximum(kr,np.clip(cv2.GaussianBlur(q,(0,0),1.2)-cv2.GaussianBlur(np.roll(q,n*2,0),(0,0),1.5),0,1)*.8)*q;x0=int(X-w/2);y0=int(Y-hh);a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+hh)
    if a1<=a0 or b1<=b0:return
    q=q[b0-y0:b1-y0,a0-x0:a1-x0,None];kr=kr[b0-y0:b1-y0,a0-x0:a1-x0,None];T=math.exp(-f*k);c=(np.array((.020,.026,.032),F)*(1-kr)+kr*np.array((.42,.50,.58),F))*T+np.array(pr,F)*(1-T);o[b0:b1,a0:a1]=o[b0:b1,a0:a1]*(1-q)+c*q
def c7(u,t):
    pr=(.33,.385,.43);kur('sahil',yon(78,14))
    gokyuzu(t=t,hz=pr,zen=(.105,.125,.155),gaz=math.radians(83),gel=.24,gw=.17,g=(.36,.12,.05),cs=.5,con=.55,cur=0,hk=2.6,drift=.02,mud=(.012,.026,.034))
    x0,y0=2048+1.2*u,2048-86+.2*u;s=kam(yaw=90,foc=900,hor=1075+2*u,px=x0,py=y0,key=yon(83,14),keyc=(.30,.20,.17),amb=(.265,.315,.365),rock=(.1,.1,.1),soil=(.2,.18,.15),snow=1.6,snh=-900,sea=0,ext=3.2e-4,fog=.0032,fogh=22,t=t);s.pz=L.yuk(2048,2048-86)+1.9;deniz(t,4.5,-1.4,.9);o,d=ciz(s)
    X=W/2+s.foc*math.tan(math.radians(7));Y=s.hor-s.foc*.245;yy,xx=np.mgrid[0:H,0:W].astype(F);r=np.hypot(xx-X,yy-Y);n=MAP(xx*.35+t*9,yy*1.2+300)[...,None];g=(np.clip((27-r)/2.2,0,1)*np.clip(1.15-(yy-Y+27)/54*.35,0,1))[...,None]*np.array((.62,.09,.03),F)+np.exp(-r/60)[...,None]*np.array((.13,.020,.006),F);o+=g*np.clip(1.5-n*1.0,.3,1)*(gokmaske(d)[...,None])
    for x,y,h,sd in((-31,120,9.5,4),(24,132,10,3),(-13,96,9,5),(38,88,9,2),(-20,52,9.5,3),(13.5,41,10.5,2),(5.2,27,8.4,3),(-3.7,14.5,10.4,5)):palm(o,s,2048+x,y0+y-.2*u if 0 else 2048-86+y,h,sd,pr,.0052,t)
    izler(o,s,2048+1.1,2048-86+17,.45);adam(o,s,2048+1.1,2048-86+17,1.8,None,t=t,seed=4,col=(.020,.024,.030),pusr=pr);sis(o,t,int(s.hor)-130,260,pr,.5,26,3,.4)
    kul(o,t,1300,c=(.62,.68,.74),v=150,rz=95,g=.75,seed=23,boy=(1.,3.0),bok=24);return o,1.05
# 8 ilk deniz: lav suya iniyor, buhar goge yukseliyor
def isinlar(o,X,Y,t,g,c,es=.9):
    q=cv2.resize(np.clip(o.mean(2)-es,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);b=q;cx,cy=X/4,Y/4
    for i in range(6):k=1+.035*2**i;M=np.array([[1/k,0,cx-cx/k],[0,1/k,cy-cy/k]],F);b=.5*(b+cv2.warpAffine(b,M,(W//4,H//4),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP))
    o+=(cv2.resize(cv2.GaussianBlur(b,(0,0),1.5),(W,H))*g)[...,None]*np.array(c,F)
CA=1024*5.
def c8(u,t):
    key=yon(22,14);kur('ada',key,.05);x0,y0=CA+90,CA-3850
    gokyuzu(t=t,hz=(.62,.47,.32),zen=(.050,.130,.165),gaz=math.radians(66),gel=.10,gw=.33,g=(1.7,.92,.34),cs=.45,con=.95,cur=0,hk=3.0,drift=.02,lava=1.15,pl=(CA,CA,1350),pc=(3,.9,.2),pr=250,mud=(.010,.050,.052))
    s=kam(yaw=90,foc=1150,hor=1035+3*u,px=x0+9*u,py=y0,pz=15+1.2*math.sin(t*.8),key=key,keyc=(1.9,1.15,.60),amb=(.12,.155,.165),rock=(.050,.046,.043),soil=(.052,.048,.044),sea=0,wet=.45,ext=3.5e-5,exth=900,fog=3.5e-4,fogh=60,t=t);deniz(t,11.,.8,1.);o,d=ciz(s);m=gokmaske(d);tz=(1015-s.pz)/1000
    duman(o,m,1,s,q=2.6,T=(.80,(.70,.48,.28)),t=t+9,cx=-.09,by=tz-.03,dist=3.85,r0=.10,k=.22,top=3.2,um=.25,wx=.16,v=.07,L=1.0,gain=2.6,dens=2.6,hg=.35,sun=(.66,.30,.55),sc=(1.35,.82,.44),am=(.12,.12,.125),un=(1.6,.45,.10))
    ky=_m('ky',kiyi);kd=(d>1700).astype(F)
    for i,(x,y) in enumerate(ky):
        duman(o,kd,1,s,q=2.6,T=(.93,(.55,.42,.30)),t=t+i*17,cx=(x-s.px)/1000,by=-s.pz/1000-.02,dist=(y-s.py)/1000-.05,r0=.034+.010*(i%3),k=.26,top=.40+.13*(i%2),um=0,wx=.55,v=.045,L=.30,gain=2.2,dens=2.3,hg=.05,sun=(.66,.30,.55),sc=(.80,.53,.32),am=(.14,.155,.165),un=(2.2,.62,.12))
    X=W/2+s.foc*math.tan(math.radians(24));isinlar(o,X,s.hor-260,t,.20,(1.,.72,.40));return o,1.25
def kiyi(): # lav kollarinin denize ulastigi noktalar
    q=np.load(CACHE+'ada.npz');l=q['lav'];h=q['h'];k=(np.abs(h)<9)&(l>.12);yy,xx=np.nonzero(k);P_=[]
    for x,y in sorted(zip(xx*5.,yy*5.),key=lambda v:v[1]):
        if y<CA and all(abs(x-a)>190 for a,_ in P_):P_.append((x,y))
    return P_[:6]
# 9 dagin eteginde yasayan koy: mavi gece
C9=1024*6.
def c9(u,t):
    key=yon(205,24);x0,y0=C9-260,C9-4500;kur('koy',key,.06,tepeek(x0,y0,170,250))
    gokyuzu(t=t,hz=(.115,.165,.27),zen=(.010,.018,.042),gaz=math.radians(90),gel=.05,gw=.5,g=(.05,.035,.03),cs=.45,con=.55,cur=0,hk=3.4,drift=.012,lava=.8,pl=(C9,C9,2350),pc=(3,.85,.15),pr=170)
    s=kam(yaw=88,foc=1000+4*u,hor=1050+3*u,px=x0,py=y0+34,key=key,keyc=(.115,.150,.235),amb=(.026,.040,.072),rock=(.075,.075,.08),soil=(.045,.055,.05),snow=.9,snh=1750,ext=5e-5,exth=1500,fog=8e-4,fogh=110,t=t);s.pz=L.yuk(x0,y0+34)+1.75;o,d=ciz(s);m=gokmaske(d)
    st=_m('st9',lambda:np.random.default_rng(4).random((900,4)));a=np.zeros((H,W),F)
    for x,y,b,c in st:
        if y*1100<1000:cv2.circle(a,(int(x*W*8),int(y*1100*8)),int(8*(.55+.5*b)),float((.10+b**6*1.1)*(.8+.2*math.sin(t*5*c+x*50))),-1,cv2.LINE_AA,3)
    lum=np.clip(1-o.mean(2)*5.5,0,1);o+=(cv2.GaussianBlur(a,(0,0),.6)*m*lum)[...,None]*np.array((.8,.9,1.1),F)
    tz=(2020-s.pz)/1000;duman(o,m,1,s,q=2.4,T=(.9,(.05,.07,.11)),t=t+70,cx=.26,by=tz-.05,dist=4.45,r0=.055,k=.13,top=2.6,um=.0,wx=.17,v=.05,L=.75,gain=1.9,dens=1.7,hg=.34,sun=(-.55,.45,-.6),sc=(.085,.105,.155),am=(.012,.017,.028),un=(1.9,.50,.09))
    ev=_m('ev',lambda:koyev(s))
    for x,y,z,g,c in ev:
        X,Y,f=izd(s,x,y,z)
        if not(0<X<W and 0<Y<H-1) or d[int(Y),int(X)]<f*.93:continue
        g_=g*(.92+.08*math.sin(t*3*c+x));isik(o,X,Y,2.4+2.0*g,np.array((1.5,.78+.2*c,.28+.25*c))*g_*.62,.75)
    sis(o,t,int(s.hor)+20,120,(.045,.066,.105),.28,9,6,.25,m=(d>900).astype(F))
    for i,(dx,hm) in enumerate(((.0,1.8),(.85,1.24))):adam(o,s,x0-1.9+dx,y0+34+8.5,hm,None,t=t,seed=i*2+2,col=(.003,.004,.007),rim=.3,rc=(.10,.13,.20))
    return o,1.75
def koyev(s):
    r=np.random.default_rng(12);E=[];mer=[(-330,1750,120,80),(-60,2050,150,60),(330,1900,130,56),(-650,2300,110,28),(560,2400,110,26)]
    for a,b,R,n in mer:
        for _ in range(n):x=s.px+a+r.normal()*R;y=s.py+b+r.normal()*R*1.3;E.append((x,y,L.yuk(x,y)+5,r.uniform(.35,1.),r.random()))
    return E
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
CAP=[(-1,4.7,[('YA BÜTÜN VOLKANLAR',56,500,.16,WH),('AYNI ANDA PATLASAYDI?',64,800,.02,WH)]),(5.3,9.5,[('KARADA, UYANABİLECEK',44,500,.16,WH),('1.350 VOLKAN',98,800,.03,AM)]),S_(10.0,14.3,'Gezegen, ateşten','bir haritaya dönerdi',AM),S_(14.9,18.3,'Kül sütunları,','kendi şimşeğini çakardı',BU),S_(18.9,21.0,'Öğle vakti,','gece olurdu',AM),S_(21.0,23.1,'Kül, kar gibi','yağardı'),S_(23.7,28.3,'Romalılar, yanardağın içinde','bir tanrı demir döver derdi',AM,50),(28.6,30.35,[('ONUN ADI',46,500,.30,WH),('VULCANUS',96,800,.08,AM)]),S_(31.0,34.9,'Güneş yıllarca solar,','yazlar gelmezdi'),S_(35.6,40.2,'Oysa ilk göğü ve ilk denizleri','bize volkanlar vermişti',AM,50),(41.2,45.6,[('BİR VOLKANIN ETEĞİNDE',50,500,.12,WH),('YAŞAR MIYDIN?',88,800,.03,WH)])]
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
    if j in(1,5,7,8):k=sm(-.05,.40,t-a[j])
    if t>45.35:k*=1-sm(45.35,45.95,t)
    im=grade(np.nan_to_num(im,nan=0,posinf=20,neginf=0),ex*k,i,j in(1,2,8));put(im,(TAG[0]*0,TAG[1],TAG[2]),540,1612,.8);put(im,TAG,540,1612,.95)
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
