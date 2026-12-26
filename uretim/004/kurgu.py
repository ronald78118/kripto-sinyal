# 004 Ya Dunya'nin halkalari olsaydi? kurgu.py s 1,2,3 | k SN dosya | BAS SON cikti.mp4 (kare)
import sys,subprocess
from sahne import *
from PIL import ImageFont,ImageFilter
cv2.setNumThreads(1);SON=46.
CUT=(4.7,9.1,13.3,17.7,21.9,27.5,32.7,41.0)
_mm={};DBG=os.environ.get('DBG')
def _m(k,f):
    if k not in _mm:_mm[k]=f()
    return _mm[k]
# 1 kiyi: aksam, halkanin ayagi denize iniyor
def c1(u,t):
    s_=gunes(25,15,95.5);key=(*yon(228,24)[:2],yon(228,24)[2]);kur('kiyi',key)
    x,y,yw=K1;s=kam(lat=25,yaw=yw,foc=720,hor=1160+3*u,px=x+.9*u,py=y-.5*u,pz=177+.35*u,sun=s_,key=key,keyc=(.30,.27,.27),amb=(.075,.095,.14),sea=0,wet=1.,cov=.16,cs=.45,cwx=.004,t=t,ringI=1.25,lutI=.50,sunI=20,sg=.3,ext=3.5e-5,fog=.0005,fogh=45,snow=0,soil=(.05,.055,.035),rock=(.07,.066,.065),night=(.0,.002,.006))
    gok(s);yildiz();deniz(t,11,2.2);o,d=ciz(s);s0=kam(yaw=yw,foc=720,hor=1160,px=x,py=y,pz=177);X,Y=_m('t1',lambda:tepe(s0,K1X,30,700));print(izd(s,X,Y,L.yuk(X,Y))) if DBG else 0;adam(o,s,X,Y,1.8*K1S,d,t=t,seed=2,col=(.008,.010,.014),rim=.25,rc=(.35,.30,.28));return o*RENK,2.3
K1=(1638,5667,202);K1X=890;K1S=11
# 2 uzay: halkanin icinden Dunya
_u={}
def tepe(s,X,z0,z1): # ekran sutununda en yuksek gorunen nokta
    la=(X-W/2)/s.foc;c,n=math.cos(s.yaw),math.sin(s.yaw);b=None
    for z in np.arange(z0,z1,.5):
        x,y=s.px+z*(c+n*la),s.py+z*(n-c*la);v=(L.yuk(x,y)-s.pz)/z
        if b is None or v>b[0]:b=(v,x,y)
    return b[1:]
RENK=np.array([1,.90,1.04],F)
def rock(n=300):
    if 'q' not in _u:
        r=np.random.default_rng(5);z=np.exp(r.uniform(math.log(9),math.log(900),n));q=np.zeros((n,7),F);q[:,2]=z;q[:,0]=r.uniform(-.62,.62,n)*z;q[:,1]=0;q[:,3]=np.clip(.55*(1-r.random(n))**-.62,0,6)*np.clip(z/70,.45,1.5);q[:,4:6]=r.uniform(0,6.28,(n,2));q[:,6]=r.integers(1,90,n);_u['q']=q;_u['h']=r.uniform(-1,1,n);_u['w']=r.uniform(-.16,.16,(n,2))
    return _u['q'].copy(),_u['h'],_u['w']
def doku():
    if 'e' in _u:return
    li=lambda a:(a.astype(F)/255)**2.2;rd=lambda f,g=1:cv2.imread(VERI+f,g);e=np.zeros((2048,4096,6),F);e[...,:3]=li(rd('earth_color_4096x2048.jpg'))[...,::-1];e[...,3]=rd('earth_clouds_4096x2048.jpg',0)/255.;e[...,4]=cv2.resize(rd('specular_map_2048x1024.jpg',0),(4096,2048))/255.;e[...,5]=(cv2.resize(rd('earth_nightlights_2048x1024.jpg',0),(4096,2048))/255.)**1.4
    m=cv2.imread(NASA+'Moon - Lunar Terrain/Moon - Lunar Terrain.jpg',0).astype(F)[700:,:];m=cv2.resize(m,(2048,2048),interpolation=cv2.INTER_AREA);m=m/np.maximum(cv2.GaussianBlur(m,(0,0),160),20)*.5;m=cv2.resize(m,(1024,1024),interpolation=cv2.INTER_AREA);m=np.hstack([m,m[:,::-1]]);m=np.ascontiguousarray(np.clip(np.vstack([m,m[::-1]]),0,1));_u['e']=e;_u['m']=m;L.doku(p(e),p(m),2048,2048)
def c2(u,t):
    doku();yildiz();nz=lambda v:v/np.linalg.norm(v);a=math.radians(-62+.8*u);P0=np.array([2.10*math.cos(a),2.10*math.sin(a),.030+.0012*u]);S=nz(np.array([math.cos(math.radians(-128)),math.sin(math.radians(-128)),.30]))
    fw=nz(-P0+np.array([0,0,.34])+.42*np.array([-math.sin(a),math.cos(a),0]));up=nz(np.array([0,0,1.])-fw*fw[2]);rg=np.cross(fw,up);ro=math.radians(-17-.5*u);rg,up=rg*math.cos(ro)+up*math.sin(ro),up*math.cos(ro)-rg*math.sin(ro);foc=1000
    w,h=int(W*SS),int(H*SS);o=np.zeros((h,w,3),F);L.uzay(p(A(*P0)),p(A(*rg)),p(A(*up)),p(A(*fw)),p(A(*S)),foc*SS,.30+.004*u,w,h,.55,1.35,p(o))
    n=np.array([rg[2],up[2],fw[2]]);q,hh,ww=rock();q[:,2]-=u*2.6;q[:,0]+=u*.35
    # halka duzlemi: n.x = -yuk
    yk=5.5;q[:,1]=(-yk-n[0]*q[:,0]-n[2]*q[:,2])/n[1]+hh*(1.2+q[:,2]*.012);q[:,4:6]+=ww*u*1.3;q=np.ascontiguousarray(q[(q[:,2]>6)]);Lc=A(S@rg,S@up,S@fw);Ec=A(-P0@rg/2.1,-P0@up/2.1,-P0@fw/2.1);zb=np.full((h,w),1e9,F);L.kayalar(p(q),len(q),p(Lc),p(Ec),foc*SS,w,h,1.9,p(o),p(zb),w/2,h/2)
    np.nan_to_num(o,copy=False,nan=0,posinf=20,neginf=0);return cv2.resize(np.minimum(o,20),(W,H),interpolation=cv2.INTER_AREA),1.15
# 3 ekvator: safak, ince isik cizgisi, durgun su, kayik
def kayik(h,t):
    q=3;S=int(h*2.6)*q;m=Image.new('L',(S,S),0);d=ImageDraw.Draw(m);u=h*q;cx=S/2;by=S*.62;Q=lambda x,y:(cx+x*u,by-y*u);b=.012*math.sin(t*1.1)
    hull=[(-1.02,.30+b),(-.80,.13+b),(-.45,.05),(0,.03),(.45,.05),(.80,.13-b),(1.06,.34-b),(.80,.225-b),(.4,.17),(0,.155),(-.4,.17),(-.80,.215+b)];d.polygon([Q(x,y-.05) for x,y in egri(hull)],fill=255)
    k=kisi(int(u*.98),t,None,1);M=np.array(m);n=k.shape[0];x0=int(cx-.16*u-n/2);y0=int(by-.10*u-n*.93);k=(k*255).astype(np.uint8);M[max(0,y0):y0+n,x0:x0+n]=np.maximum(M[max(0,y0):y0+n,x0:x0+n],k[max(0,-y0):]);m=Image.fromarray(M);d=ImageDraw.Draw(m);sw=.05*math.sin(t*1.1);d.line([Q(.02,.62),Q(.26+sw,1.18)],fill=255,width=int(u*.022));d.line([Q(.02,.62),Q(-.30-sw,-.10)],fill=255,width=int(u*.022));d.line([Q(-.10,.70),Q(.0,.58)],fill=255,width=int(u*.06))
    return np.array(m.resize((S//q,S//q),Image.LANCZOS)).astype(F)/255
def c3(u,t):
    s_=gunes(.9,10,-93);s=kam(lat=.9,yaw=-3,foc=760,hor=1235+5*u,px=1.2*u,pz=7.5,sun=s_,key=s_,keyc=(.05,.04,.04),amb=(.16,.13,.15),mode=1,sea=0,cov=.34,cs=.42,cwx=.004,t=t,ringI=1.7,lutI=.75,sunI=30,sg=.2,ext=5e-5,fog=.0022,fogh=16,night=(.001,.002,.006));gok(s);deniz(t,3.0,.6,1.);o,d=ciz(s)
    X=640-6*u;f=70.;Y=s.hor+s.foc*s.pz/f;k=kayik(1.75*s.foc/f*4.2,t);yapis(o,s,k,X,Y,20,col=(.010,.012,.017),ay=.62);r=k[::-1].copy();n=r.shape[0];j=np.arange(n);dx=(np.sin(j*.55+t*3)*1.6+np.sin(j*.21-t*2)*2.2)*np.clip((j-n*.38)/40,0,1);r=np.stack([np.roll(r[i],int(dx[i])) for i in j]);r*=(np.clip(1-(j-n*.38)/(n*.55),0,1)*.75)[:,None];r[:int(n*.38)]=0;yapis(o,s,r.astype(F),X,Y,20,col=(.03,.032,.045),ay=.38);return o,1.9
# 4 kuzey: karli daglar, dev kemer, yuruyen dagcilar
def c4(u,t):
    s_=gunes(42,14,84);kur('dag',s_);x,y,z,yw=K4;s=kam(lat=42,yaw=yw+.35*u,foc=1050,hor=1090+4*u,px=x,py=y,pz=z+1.8*u,sun=s_,key=s_,keyc=(1.9,1.10,.58),amb=(.10,.14,.235),snow=1.45,snh=600,ringI=.85,lutI=.36,ext=3e-5,cov=.12,t=t,cwx=.004,fog=.0004,fogh=250);gok(s);o,d=ciz(s);s0=kam(lat=42,yaw=yw,foc=1050,hor=1090,px=x,py=y,pz=z)
    for i in range(5):
        X=70+i*62+7*u;q=tepe(s0,X,60,1500);r=adam(o,s,*q,K4H,t=t,ph=t*4+i*1.7,seed=i,col=(.015,.017,.024),rim=-.4,rc=(1.6,.9,.45))
        if DBG:print(r)
    return o,1.2
K4=(23220,10380,2403,-97);K4Y=((150,1500),(500,1650));K4H=5.
_y={}
def yol(s,Pts,n,k,ar): # ekranda verilen yol boyunca n kisi
    q=(s.px,s.py,Pts)
    if q not in _y:_y[q]=np.array([yer(s,*a) for a in Pts])
    Q=_y[q];l=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];l/=l[-1];return [(np.interp(v,l,Q[:,0]),np.interp(v,l,Q[:,1])) for v in [k+.02+i*ar for i in range(n)]]
# 5 dikili taslar: mavi saat
def taslar():
    r=np.random.default_rng(12);T=[];n=16;R=46
    for i in range(n):
        a=2*math.pi*(i+.5)/n;x,y=K5[0]+R*math.cos(a),K5[1]+R*math.sin(a);h=21+2.5*r.random();g=L.yuk(x,y)-1.5
        if i in(9,):h*=.5
        T.append((x,y,g,a+math.pi/2,r.uniform(-.03,.03),3.3+.7*r.random(),1.9,h,i+1))
    for i in(1,2,3,5,6,11,12,13,14):
        a,b=T[i],T[(i+1)%n];x,y=(a[0]+b[0])/2,(a[1]+b[1])/2;d=math.hypot(a[0]-b[0],a[1]-b[1]);T.append((x,y,min(a[2]+a[7],b[2]+b[7])-.9,math.atan2(b[1]-a[1],b[0]-a[0]),0,d*.5+2.2,2.1,3.6,i+30))
    return T
K5=(1500,2200)
def c5(u,t):
    s_=gunes(38,16,112);key=yon(-112,26);kur('ova',key);s=kam(lat=38,yaw=-90,foc=1080,hor=1150+3*u,px=K5[0]+6-1.6*u,py=K5[1]+122-2.2*u,sun=s_,key=key,keyc=(.36,.32,.29),amb=(.050,.066,.105),ringI=.75,lutI=.8,nlut=.004,cov=.16,cs=.5,t=t,cwx=.003,starI=.25,ext=4e-5,fog=.0030,fogh=9,soil=(.062,.062,.045),night=(.0010,.002,.0048));s.pz=L.yuk(s.px,s.py)+3.4;gok(s);yildiz();o,d=ciz(s,taslar=taslar())
    for i,(a,b) in enumerate(((-7,80),(-5.2,79),(5,70),(11,74),(-10,72))):adam(o,s,K5[0]+a,K5[1]+b-u*.35,1.8,d,t=t,ph=t*3.6+i*1.9 if i!=3 else None,seed=i+1,col=(.002,.0025,.004),rim=0)
    return o,3.2
# 6 gece sehri: Dunya'nin golgesi halkada geziyor (hizlandirilmis)
def sehir():
    r=np.random.default_rng(21);B=[]
    for i in range(210):
        d=1750+1100*r.random()**1.2;x=(r.random()-.5)*2300;c=math.exp(-((x+90)/360)**2)+.55*math.exp(-((x-600)/200)**2);h=22+55*r.random()+c*(60+250*r.random()**1.7);w=13+15*r.random();B.append((x,-d,w,w*r.uniform(.7,1.2),h,i+3))
        if h>150:B.append((x,-d,w*.62,w*.6,h*(1.10+.12*r.random()),i+400));r.random()<.5 and B.append((x,-d,1.2,1.2,h*1.42,i+700))
    return B
def c6(u,t):
    ha=108+11.5*u;s_=gunes(33,14,ha);lf=1-.6*sm(1,5,u);key=yon(-90,30);s=kam(lat=33,yaw=-90+.25*u,foc=1000,hor=1115,px=10*u,pz=15,sun=s_,key=key,keyc=(.055*lf,.05*lf,.048*lf),amb=(.010*lf,.0125*lf,.019),mode=1,sea=0,ringI=.40,lutI=1.,nlut=.0022*lf,cov=.13,cs=.45,t=t,cwx=.02,starI=.10,ext=4.5e-5,fog=.00020,fogh=60,lit=.42,sunI=0,sg=0,sr=0,night=(.0008,.0013,.0030));gok(s);yildiz();deniz(t,4.5,1.2,1.);o,d=ciz(s,B=sehir(),satir=1340)
    yy=1330;o[yy:]=o[yy:]*0+np.array([.0016,.002,.003],F);o[yy:yy+3]=np.array([.014,.013,.014],F)*lf
    for x in range(-40+int(6*u)%1,1130,118):o[yy-62:yy,x:x+6]=.002
    o[yy-66:yy-59]=np.array([.006,.006,.008],F)
    for i,(x,h,sd) in enumerate(((388,205,1),(462,190,3))):yapis(o,s,kisi(h,t,None,sd),x-2*u,yy+3,3,col=(.0016,.002,.003))
    return o,5.2
# 7 kis: Gunes halkanin arkasinda
def c7(u,t):
    ha=21+5.4*u;s_=gunes(42,-23,ha);mid=gunes(42,-23,37);kur('buz',mid,.05);x,y=K7;az=math.degrees(math.atan2(mid[1],mid[0]));lf=1-.68*sm(.5,2.6,u)
    s=kam(lat=42,yaw=az+1,foc=1250,hor=1150,px=x+1.2*u,py=y,sun=s_,key=mid,keyc=(1.15*lf,.86*lf,.66*lf),amb=(.10*(.4+.6*lf),.135*(.4+.6*lf),.195*(.45+.55*lf)),snow=2.5,snh=-900,ringI=.85,lutI=.17*(.35+.65*lf),sunI=12,sg=.5,sr=.0125,cov=.10,cs=.5,t=t,cwx=.004,ext=6e-5,fog=.0011,fogh=22);s.pz=L.yuk(x,y)+K7Z+.4*u;gok(s,3e-6);o,d=ciz(s);kar(o,t,s,.35+.65*lf)
    s0=kam(yaw=az+1,foc=1250,hor=1150,px=x,py=y,pz=L.yuk(x,y)+K7Z)
    for i,q in enumerate(yol(s0,K7Y,7,.05+u*.012,.115)):adam(o,s,*q,1.8,d,t=t,ph=t*3.6+i*1.7,seed=i,col=(.02,.024,.034),rim=0,rc=(1,.7,.5))
    return o,1.6
K7=(3000,3000);K7Z=9;K7Y=((250,1330),(800,1240))
KN=sum(cv2.resize(np.random.default_rng(j+60).random((12*2**j,6*2**j)).astype(F),(2400,700),interpolation=cv2.INTER_CUBIC)*.55**(j+1) for j in range(6))
def kar(o,t,s,g): # yerde savrulan kar
    m=cv2.warpAffine(KN,np.array([[1,0,-(t*330)%1200-600],[0,1,-20]],F),(W,650),borderMode=cv2.BORDER_REFLECT);m=np.clip((m-.62)*2.6,0,.55)*np.clip(np.arange(650)/140,0,1)[:,None]*np.clip((650-np.arange(650))/200,0,1)[:,None];y0=int(s.hor)+10;q=o[y0:y0+650];n=len(q);q[:]=q*(1-m[:n,:,None])+m[:n,:,None]*np.array([.30,.30,.33],F)*g
# 8 ordovisiyen: ciplak kara, goktasi yagmuru
def c8(u,t):
    s_=gunes(24,12,96);key=yon(-140,20);kur('ilkel',key);x,y,z,yw=K8;s=kam(lat=24,yaw=yw-.5*u,foc=800,hor=1330+5*u,px=x,py=y,pz=z+2.*u,sun=s_,key=key,keyc=(.55,.36,.27),amb=(.075,.075,.105),ringI=.95,lutI=.62,cov=.10,t=t,cwx=.004,ext=4.5e-5,fog=.0005,fogh=230,rock=(.115,.085,.07),soil=(.10,.075,.058),sunI=20,sg=.2);gok(s,1.1e-5);o,d=ciz(s);f=gok_tasi(o,d,u,s);return o*RENK,2.3
K8=(16610,2420,977,-143)
MT=np.random.default_rng(8);MT=[(MT.uniform(.2,7.6),MT.uniform(-100,1000),MT.uniform(-60,560),MT.uniform(.55,.95),MT.uniform(.25,1)**1.5) for _ in range(46)]+[(2.1,120,60,1.6,3.2),(5.2,60,-40,1.7,4.2)]
def _x():pass
def gok_tasi(o,d,u,s):
    a=np.zeros((H//2,W//2,3),F);T=0
    for t0,x,y,du,g in MT:
        k=(u-t0)/du
        if not 0<k<1.35:continue
        an=math.radians(47+(x%13)-6);v=(620 if g<2 else 760);L1=v*min(k,1);L0=v*max(0,k*1.25-.55-(.25 if g>2 else 0));n=110;fa=(1-sm(1,1.35,k))*sm(0,.15,k)
        for i in range(n):
            r=L0+(L1-L0)*(i+.5)/n;X,Y=(x+math.cos(an)*r)/2,(y+math.sin(an)*r)/2;b=((i+1)/n)**2.2*g*fa*(1+.25*math.sin(i*1.7+u*40));w=.62+(g>2)*1.3*((i/n)**3)
            if 0<=X<W//2-1 and 0<=Y<H//2-1 and d[int(Y*2),int(X*2)]>1e8:cv2.circle(a,(int(X*8),int(Y*8)),int(w*8*.55),(b*1.0*1.0,b*(.55+.35*i/n),b*(.28+.5*i/n)),-1,cv2.LINE_AA,3) if b>a[int(Y),int(X),0] else None
        T+=g*fa*(k<1)
    g1=cv2.GaussianBlur(a,(0,0),1.0)*2.6+cv2.GaussianBlur(a,(0,0),6)*1.0+cv2.GaussianBlur(a,(0,0),26)*1.6;o+=cv2.resize(g1,(W,H),interpolation=cv2.INTER_LINEAR);return T
# 9 son: zirvede tek insan, safak
def c9(u,t):
    s_=gunes(36,14,-99.5);key=yon(35,9);kur('dag',key);x,y,yw=K9;q=_m('p9',lambda:tepe(kam(yaw=yw,foc=1150,hor=1130,px=x,py=y,pz=K9Zz),K9X,25,900));g=L.yuk(*q)
    z=K9Zz+.7*u;s=kam(lat=36,yaw=yw+.3*u,foc=1150+4*u,hor=870,px=x,py=y,pz=z,sun=s_,key=key,keyc=(.50,.30,.27),amb=(.075,.085,.135),snow=1.5,snh=500,ringI=.85,lutI=.55,sunI=20,starI=.05,ext=3.2e-5,cov=.14,t=t,cwx=.004,fog=.0008,fogh=330,sg=.2);gok(s,8e-6);yildiz();o,d=ciz(s);r=adam(o,s,*q,K9H,None,t=t,seed=4,col=(.016,.018,.025),rim=-.4,rc=(.6,.38,.34))
    if DBG:print(g,L.yuk(x,y),r)
    return o*np.array([1,.86,1.02],F),2.4
K9=(72,7008,-90);K9X=560;K9Zz=2250;K9H=23.
SH_=(c1,c2,c3,c4,c5,c6,c7,c8,c9)
try:from yerler import *
except ImportError:pass
# ---- yazi
FD='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(z,w):f=ImageFont.truetype(FD,z);f.set_variation_by_axes([w]);return f
def text(l,z,w=600,tr=.06,col=(1,1,1)):
    f=font(z,w);ws=[f.getlength(c) for c in l];tw=sum(ws)+tr*z*(len(l)-1);A_=int(tw)+120;B=int(z*1.5)+90;m=Image.new('L',(A_,B),0);d=ImageDraw.Draw(m);x=60
    for c,a in zip(l,ws):d.text((x,B/2),c,font=f,fill=255,anchor='lm');x+=a+tr*z
    t=np.array(m).astype(F)/255;s=np.array(m.filter(ImageFilter.GaussianBlur(16))).astype(F)/255;s2=np.array(m.filter(ImageFilter.GaussianBlur(3))).astype(F)/255;assert tw<=930,(l,tw);return t,np.clip(s*.95+s2*.45,0,.75),np.array(col,F)*255
WH=(1,.985,.95);AM=(1,.80,.52);BU=(.70,.87,1)
S_=lambda a,b,l1,l2,c=BU,z=56:(a,b,[(l1,z,600,.02,WH),(l2,z,600,.02,c)])
CAP=[(-1,4.4,[('YA DÜNYA’NIN',62,500,.26,WH),('HALKALARI OLSAYDI?',72,800,.03,WH)]),S_(5.0,8.8,'Gökyüzünde,','taştan bir nehir akardı',AM),S_(9.4,13.0,'Ekvatorda, incecik','bir ışık çizgisi',AM),S_(13.6,17.4,'Kuzeyde, dağları aşan','dev bir kemer'),S_(18.0,21.6,'Eskiler ona, belki','“tanrıların köprüsü” derdi',AM),S_(22.2,27.2,'Gece, Dünya’nın gölgesi','üstünde saat gibi gezerdi'),S_(27.8,32.4,'Kışın Güneş’i örter,','soğuğu derinleştirirdi'),S_(33.0,35.8,'Ve belki, bu','çoktan yaşandı',AM),(36.1,40.7,[('466 MİLYON',92,800,.05,AM),('YIL ÖNCE',60,500,.30,WH)]),(41.4,45.5,[('BU GÖĞÜN ALTINDA',56,500,.12,WH),('YAŞAR MIYDIN?',88,800,.04,WH)])]
CS=[(a,b,[text(l,z,w,tr,c) for l,z,w,tr,c in Ls],[q[1] for q in Ls]) for a,b,Ls in CAP];TAG=text('KURGU SENARYO',22,600,.22,WH)
def put(im,s,cx,cy,k):
    t,sh,c=s;h,w=t.shape;x=int(round(cx-w/2));y=int(round(cy-h/2));x0,x1=max(0,x),min(W,x+w);r=im[y:y+h,x0:x1];a=(sh[:,x0-x:x1-x]*k)[...,None];r*=1-a;a=(t[:,x0-x:x1-x]*k)[...,None];r*=1-a;r+=c*a
yy_,xx_=np.mgrid[0:H,0:W].astype(F);VG=(1-.36*np.clip((((xx_-W/2)/W*1.25)**2+((yy_-H*.48)/H*1.15)**2)*1.9,0,1))[...,None]
def grade(o,ex,i,uz=False):
    o=np.maximum(o*ex,0);b=cv2.resize(np.maximum(o-.8,0),(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),5)*.35+cv2.GaussianBlur(b,(0,0),26)*.40;o=o+cv2.resize(b,(W,H))*np.array([.30,.24,.20],F)
    c=aces(o*VG);l=(c@np.array([.25,.62,.13],F))[...,None];c=l+(c-l)*(.92 if uz else .76);d=1-l;c=c+np.array([-.014,.001,.018],F)*d*d;c=np.clip(c,0,1);c=c*(1-.10)+.10*(c*c*(3-2*c))
    r=np.random.default_rng(i);n=cv2.resize(r.normal(0,1,(H*2//3,W*2//3)).astype(F),(W,H))[...,None];return np.clip(c*255+n*(2.2+6.*l*(1-l)),0,255).astype(F)
def frame(i):
    t=i/30;j=sum(t>=c-1e-6 for c in CUT);a=(0,)+CUT;im,ex=SH_[j](t-a[j],t);k=1.
    if j in(2,7):k=sm(-.05,.4,t-a[j])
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
