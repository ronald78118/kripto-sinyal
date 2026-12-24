import sys,subprocess,math,numpy as np,cv2
cv2.setNumThreads(1)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from gezegen import *
from yer import ice
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
SON=43.0;WH=(255,255,255);YE=(255,214,74)
def text(l,size,col,sh=10):
    f=ImageFont.truetype(FP,size);w=int(f.getlength(l))+90;h=int(size*1.3)+80;m=Image.new('L',(w,h),0);ImageDraw.Draw(m).text((w/2,h/2),l,font=f,fill=255,anchor='mm')
    a=lambda q:np.array(q).astype(F)/255
    t=a(m);s=np.maximum(np.clip(a(m.filter(ImageFilter.GaussianBlur(sh)))*1.6,0,.72),np.clip(a(m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5))),0,1)*.85);A=t+s*(1-t)
    return (np.array(col,F)*(t/np.maximum(A,1e-4))[...,None]),A
def put(im,s,cx,cy,k=1.):
    if k<=0:return
    c,a=s;h,w=a.shape;x=int(round(cx-w/2));y=int(round(cy-h/2));x0,x1=max(0,x),min(W,x+w);A=(a[:,x0-x:x1-x]*k)[...,None];im[y:y+h,x0:x1]=im[y:y+h,x0:x1]*(1-A)+c[:,x0-x:x1-x]*A
# (bas, son, [(satir, renk, giris)], punto)
CAP=[(0,3.3,[('YA GÜNEŞ',WH,-1),('SÖNSEYDİ?',YE,-1)],128),
(3.6,8.0,[('İlk 8 dakika',YE,3.6),('hiçbir şey fark etmezdik',WH,5.0)],64),
(8.4,12.1,[('Sonra gündüz,',WH,8.4),('bir anda geceye dönerdi',YE,9.7)],64),
(12.5,15.4,[('Ay, saniyeler içinde',WH,12.5),('kararırdı',YE,14.0)],68),
(15.7,19.8,[('Jüpiter ise bir saatten',WH,15.7),('uzun süre parlardı',YE,17.2)],66),
(20.2,24.8,[('1 haftada ortalama sıcaklık',WH,20.2),('-18 °C',YE,22.6)],62),
(25.2,29.7,[('1 yılda -70 °C:',YE,25.2),('denizlerin üstü buz tutardı',WH,27.3)],62),
(30.0,34.9,[('Altındaki okyanus yüz binlerce yıl',WH,30.0),('sıvı kalırdı: tıpkı Europa gibi',YE,32.0)],50),
(35.4,39.0,[('Sonunda hava bile',WH,35.4),('donup yere yağardı',YE,36.9)],68),
(39.5,99,[('Peki sence',WH,39.5),('ilk ne yapardık?',YE,40.2)],78)]
CS=[(a,b,[(text(l,z,c),t) for l,c,t in L],z) for a,b,L,z in CAP]
for a,b,L,z in CS:
    for s,_ in L:assert s[1].shape[1]-90<=960,s[1].shape
TAG=text('Kurgu senaryo',28,(228,231,238),5)
_c={}
def lab(l,z=62,col=WH):
    if (l,z,col) not in _c:_c[l,z,col]=text(l,z,col,9)
    return _c[l,z,col]
def moon():
    a=rd(P+'Moon/Moon.jpg');g=cv2.GaussianBlur(a.max(2),(0,0),2);c=max(cv2.findContours((g>28).astype(np.uint8),0,1)[0],key=cv2.contourArea);(x,y),r=cv2.minEnclosingCircle(c);r-=5;n=1500
    m=cv2.warpAffine(a,np.array([[n/2/r,0,n/2-x*n/2/r],[0,n/2/r,n/2-y*n/2/r]],F),(n,n),flags=cv2.INTER_CUBIC).astype(F);g=m.mean(2,keepdims=True);m=g+(m-g)*.3;m=np.clip((m-60)*1.3+45,0,255);return lin(m)*np.array([1,.955,.88],F)
_m=[]
def moonsc(t,k):
    if not _m:_m.append(moon())
    R=470+7*t;cx,cy=540,790;A=np.array([[R/750,0,cx-R],[0,R/750,cy-R]],F);m=cv2.warpAffine(_m[0],A,(W,H),flags=cv2.INTER_AREA);r=np.hypot(gx-cx,gy-cy)/R;i=np.clip((1-r)*R+.5,0,1)[...,None]
    gl=np.exp(-np.clip(r-1,0,9)*5)[...,None]*.018*k;return (m*1.05*k+m*.006)*i+(stars(1700,900,1.4,40)*(.3+.7*(1-k))+gl)*(1-i)
def base(t):
    i=int(t*30)
    if t<3.4:return sun(t,i,.98*sm(1.15,3.2,t)+.02*sm(3.0,3.3,t) if t>1.15 else 0.)*(1-.55*sm(2.9,3.4,t)),1.
    if t<12.3:
        u=t-3.4;d=1-sm(9.75,10.05,t);z=1+.028*u
        return earth(540,985+3*u,740*z,23,24+.55*u,(-.60,.30,.64),day=d,night=.55+.45*sm(9.9,10.8,t)+.1,amb=.05*sm(9.8,11,t),drift=u*.00035),.95+.15*(1-d)
    if t<15.5:u=t-12.3;return moonsc(u,1-sm(13.9,14.55,t)),1.
    if t<20:u=t-15.5;return globe('Jupiter/Jupiter.jpg',540,800,350*(1+.045*u),-3,-150+9*u,(-.50,.12,.85),1.45,sat=.55,st=stars(700,900,1.4,70)),1.
    if t<25:u=t-20;return earth(540,850,455+9*u,24,42+3*u,(-.62,.3,.6),day=0,night=.8*(1-.65*sm(20.5,24.5,t)),frost=.14+.40*sm(20.3,24.9,t),amb=.27,drift=u*.0004,st=stars(1200,400,1.4,15)),1.
    if t<29.8:u=t-25;return ice(u,i,(25.7+.33*u*math.sin(.73),3.1+.05*u,82.57+.33*u*math.cos(.73),.73-.012*u,.03,1150+10*u)),.62
    if t<35.2:u=t-29.8;return globe('Jupiter - Europa/Jupiter - Europa.jpg',540,900,640+16*u,6,150+5*u,(-.62,.35,.62),.92,tint=(1,.90,.76),bump=1.5,st=stars(1900,700,1.4,-20)),1.
    if t<39.3:u=t-35.2;return ice(u,i,(52.76+.25*u*math.sin(2.85),2.9,48.51+.25*u*math.cos(2.85),2.85+.012*u,.03,1150),snow=.9*sm(35.0,36.2,t),starpos=(700,500,1.6,-30)),.58
    u=t-39.3;return earth(540,850,470-14*u,18,30+4*u,(-.62,.3,.6),day=0,night=0,frost=1.,amb=.72,drift=0,st=stars(1200,400,1.4,15)),1.
CUT=(3.4,12.3,15.5,20,25,29.8,35.2,39.3)
def frame(i):
    t=i/30;b,ex=base(t);k=1.
    for c in CUT:
        d=t-c
        if -.10<d<.14:k=min(k,abs(d)/.12 if d<0 else (d+.02)/.14)
    im=tone(b*max(0.,min(1,k)),i,ex=ex).astype(F)
    put(im,TAG,540,1610)
    if 3.6<t<9.8:
        s=int(round(500*(1-sm(4.2,9.75,t))));put(im,lab(f'{s//60}:{s%60:02d}',110,YE if s<60 else WH),540,265,sm(3.6,3.9,t)*(1-sm(9.7,9.8,t)));put(im,lab('Son ışığın gelmesine',34),540,180,sm(3.6,3.9,t)*(1-sm(9.7,9.8,t)))
    if 20.1<t<29.7:
        c=round(15-33*sm(20.6,24.4,t)-55*sm(25.3,28.4,t));put(im,lab(f'{c} °C',104,(150,205,255) if c<0 else WH),540,265,sm(20.1,20.4,t)*(1-sm(29.5,29.7,t)));put(im,lab('Tahmini ortalama sıcaklık',34),540,180,sm(20.1,20.4,t)*(1-sm(29.5,29.7,t)))
    for a,e,L,z in CS:
        if a<=t<e:
            lh=z*1.26
            for j,(s,q) in enumerate(L):
                g=sm(q,q+.22,t) if q>=0 else 1;put(im,s,540,1420+(j-.5)*lh+14*(1-g),g*(1-sm(e-.2,e,t)))
    return np.clip(im,0,255).astype(np.uint8)
if sys.argv[1]=='s':
    a=[cv2.resize(frame(int(float(x)*30)),(400,711),interpolation=3) for x in sys.argv[2].split(',')];n=(len(a)+1)//2
    a+=[a[-1]*0]*(2*n-len(a));cv2.imwrite(V+'f.jpg',np.vstack([np.hstack(a[:n]),np.hstack(a[n:])])[...,::-1])
elif sys.argv[1]=='k':cv2.imwrite(sys.argv[3],frame(int(float(sys.argv[2])*30))[...,::-1])
else:
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 20 -maxrate 9M -bufsize 14M -preset veryfast -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {o}.tmp.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i).tobytes())
    p.stdin.close();r=p.wait();r or __import__('os').rename(o+'.tmp.mp4',o);sys.exit(r)
