import cv2,numpy as np,sys,subprocess,math
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,DUR=1080,1920,30,40.0
rng=np.random.default_rng(4)
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def sm(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def noise(n,octs,seed):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32);amp=1
    for k in octs:
        o+=amp*cv2.resize(r.random((k,k)).astype(np.float32)-.5,(n,n),interpolation=cv2.INTER_CUBIC);amp*=.6
    return o
def sphere(n):
    y,x=np.mgrid[0:n,0:n].astype(np.float32);x=(x-n/2+.5)/(n/2-2);y=(y-n/2+.5)/(n/2-2);r2=x*x+y*y
    return x,y,np.sqrt(np.clip(1-r2,0,1)),np.clip((1-np.sqrt(r2))*(n/2)+.5,0,1)
def moon(n=1040):
    x,y,z,a=sphere(n);h=noise(n,[40,90,200,420],2)*.05
    for i in range(520):
        th=rng.random()*6.283;q=math.sqrt(rng.random())*.97;cx,cy=q*math.cos(th),q*math.sin(th);R=.008+.075*rng.random()**5
        sq=max(.3,math.sqrt(1-q*q));dx,dy=x-cx,y-cy;u=(dx*math.cos(th)+dy*math.sin(th))/sq;v=-dx*math.sin(th)+dy*math.cos(th)
        d=np.sqrt(u*u+v*v)/R;h+=R*2.2*(np.exp(-((d-1)/.22)**2)*.35-np.where(d<1,(1-d*d)*.55,0))
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)
    m=np.clip((cv2.GaussianBlur(noise(n,[5,9,18,40],7),(0,0),4)-.02)*5,0,1)
    alb=.86-.36*m+noise(n,[60,150,300],9)*.12
    L=np.array([-.45,-.4,.8]);lit=np.clip(x*L[0]+y*L[1]+z*L[2]-(gx*L[0]+gy*L[1])*3.2,0,1.25)**.75
    g=np.clip(alb*(.05+lit)*245,0,255);return np.dstack([g,g*.965,g*.89]).astype(np.float32),a
def earth(n):
    x,y,z,a=sphere(n);land=cv2.GaussianBlur(noise(n,[4,8,16,34],21),(0,0),1);cl=noise(n,[6,14,30,60],33)
    l=np.clip((land-.04)*14,0,1)[...,None];c=np.clip((cl-.1)*4,0,1)[...,None]*.85
    col=np.array([18,70,150])*(1-l)+np.array([70,120,62])*l;col=col*(1-c)+np.array([240,244,250])*c
    lit=np.clip(-.6*x-.45*y+.66*z,0,1)[...,None]**.8;rim=((1-z)**3)[...,None]*np.array([70,140,255])*.8
    return np.clip(col*(.05+lit*1.15)+rim*(.25+lit),0,255).astype(np.float32),a
def blend(im,s,a,x,y,k=1.):
    h,w=a.shape;x=int(round(x));y=int(round(y));x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0:return
    A=(a[y0-y:y1-y,x0-x:x1-x]*k)[...,None];im[y0:y1,x0:x1]=(im[y0:y1,x0:x1]*(1-A)+s[y0-y:y1-y,x0-x:x1-x]*A).astype(np.uint8)
def text(lines,size,cols,stroke=9):
    f=ImageFont.truetype(F,size);d=ImageDraw.Draw(Image.new('L',(1,1)));lh=int(size*1.2)
    w=int(max(d.textlength(l,f) for l in lines))+60;im=Image.new('RGBA',(w,lh*len(lines)+50),(6,10,24,0));d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):d.text((w/2,20+i*lh+lh/2),l,font=f,fill=cols[i%len(cols)],anchor='mm',stroke_width=stroke,stroke_fill=(6,10,24,255))
    n=np.array(im).astype(np.float32);return n[...,:3],n[...,3]/255
MO,MA=moon();EN=300;EA,EAa=earth(EN)
# backgrounds
yy=np.linspace(0,1,H)[:,None,None]
sky=(np.array([7,10,28])*(1-yy)+np.array([38,52,98])*yy)
sky=np.repeat(sky,W,1)+rng.random((H,W,1))*1.5
space=np.full((H,W,3),(5,6,16),np.float32)+np.clip(cv2.resize(noise(512,[3,6,12,30],50),(W,H))[...,None],0,1)*np.array([26,20,48])
for im,n in((sky,420),(space,900)):
    for i in range(n):
        x,y=rng.integers(3,W-3),rng.integers(3,H-3);b=60+195*rng.random()**3;cv2.circle(im,(int(x),int(y)),1 if b<190 else 2,(b,b,b*.95),-1,cv2.LINE_AA)
sky=np.clip(sky,0,255).astype(np.uint8);space=np.clip(space,0,255).astype(np.uint8)
g=np.exp(-((np.mgrid[0:270,0:270]-135)**2).sum(0)/(2*52**2)).astype(np.float32)
HZ=1250
# city
city=np.zeros((420,W,3),np.uint8);ca=np.zeros((420,W),np.float32);wins=[]
for lay,(col,mn,mx) in enumerate((((30,40,74),120,300),((14,19,40),60,215))):
    x=-10
    while x<W:
        w=int(rng.integers(48,104));h=int(rng.integers(mn,mx)*(.55+.45*math.sin(math.pi*min(1,max(0,x/W)))));city[420-h:,max(0,x):x+w]=col;ca[420-h:,max(0,x):x+w]=1
        for wy in range(420-h+12,410,20):
            for wx in range(x+9,x+w-10,16):
                if 0<=wx<W-8:
                    if lay==1:city[wy:wy+9,wx:wx+7]=col
                    if rng.random()<.42:city[wy:wy+9,wx:wx+7]=(255,206,120) if lay else (150,130,110)
        x+=w+int(rng.integers(0,14))
KEY=[(0,20.9),(2.5,20.9),(3.4,1),(7,1),(8.2,2),(12,2),(13.2,4),(17,4),(18.6,10),(22.4,10),(24.6,20.9),(40,20.9)]
def mult(t):
    for (a,x),(b,y) in zip(KEY,KEY[1:]):
        if t<=b:return math.exp(math.log(x)+(math.log(y)-math.log(x))*sm(a,b,t))
    return 20.9
def flood(t):return 330*sm(7.4,8.6,t)*.16+330*.42*sm(12.4,14,t)+330*.75*sm(17.6,20,t) if t>3 else 330*1.33*(1-sm(2.5,3.4,t))
WH=(255,255,255,255);YE=(255,214,74,255)
CAP=[(0,2.6,['YA AY','YAKLAŞSAYDI?'],112,[WH,YE]),(3.5,7,['Bugün Ay bizden','384.400 km uzakta'],70,[WH,YE]),
(8,12,['Yarı mesafede gelgitler','8 KAT güçlenirdi'],68,[WH,YE]),(13,17,['Çeyreğinde 64 KAT:','kıyıları su basardı'],68,[YE,WH]),
(18.4,22.4,['Onda birinde gökte','10 KAT büyük görünürdü'],68,[WH,YE]),(23.6,27.4,['18.000 km civarında ise','geri dönüş yok...'],68,[WH,YE]),
(28,31,['Dünya\'nın çekimi','Ay\'ı PARÇALARDI'],74,[WH,YE]),(31.4,35,['Ve enkazdan','DÜNYA\'NIN HALKALARI'],74,[WH,YE]),
(35.4,40.1,['Sırada hangi','"Ya ... olsaydı?" var?','Yorumlara yaz'],72,[WH,YE,WH])]
CS=[text(c[2],c[3],c[4]) for c in CAP];LB=[text([s],34,[(176,196,235,255)],4) for s in('UZAKLIK','GELGİT GÜCÜ')]
cache={}
def num(s):
    if s not in cache:
        if len(cache)>50:cache.clear()
        cache[s]=text([s],62,[WH],6)
    return cache[s]
fmt=lambda v:f'{int(v):,}'.replace(',','.')
NP=9000;pu=rng.normal(0,1,NP);pr=rng.normal(0,1,NP);pj=rng.normal(0,1,(NP,2));pb=.45+.55*rng.random(NP);ps=rng.random(NP)
X=np.arange(0,W+12,12)
def coast(t):
    im=sky.copy();m=mult(t);D=46*m*(1+.012*math.sin(t*1.3) if m>5 else 1);cx,cy=560,790
    gs=int(D*2.3+260);G=cv2.resize(g,(gs,gs));x0,y0=int(cx-gs/2),int(cy-gs/2);a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+gs),min(H,y0+gs)
    k=(G[b0-y0:b1-y0,a0-x0:a1-x0]*.55)[...,None]*np.array([120,140,190],np.float32);im[b0:b1,a0:a1]=np.minimum(255,im[b0:b1,a0:a1]+k).astype(np.uint8)
    d=max(8,int(round(D)));it=cv2.INTER_AREA if d<1040 else cv2.INTER_LINEAR
    blend(im,cv2.resize(MO,(d,d),interpolation=it),cv2.resize(MA,(d,d),interpolation=it),cx-d/2,cy-d/2)
    sh=(4*math.sin(t*23)*sm(18,24,t)) if t>3 else 0
    blend(im,city.astype(np.float32),ca,sh,HZ-420+4)
    fl=flood(t);amp=5+17*fl/440
    cols=[(24,44,92),(18,35,78),(13,26,62),(9,19,48),(6,13,36)]
    for i,c in enumerate(cols):
        base=HZ-fl+i*i*26+i*32;A=amp*(1+i*.55)
        y=base+A*np.sin(X/(70+45*i)+t*(1.5+.25*i)+i*2)+A*.5*np.sin(X/(31+17*i)-t*(2.1)+i)
        pts=np.vstack([np.column_stack([X,y]),[[W+12,H],[0,H]]]);cv2.fillPoly(im,[np.round(pts*16).astype(np.int32)],c,cv2.LINE_AA,4)
        cv2.polylines(im,[np.round(np.column_stack([X,y])*16).astype(np.int32)],False,tuple(min(255,int(v*1.9+12)) for v in c),2,cv2.LINE_AA,4)
    ov=im.copy();top=HZ-fl+18
    for i in range(34):
        q=i/34;y=top+q*q*(H-top);w=(D*.32+16+q*70)*(.55+.45*math.sin(i*2.4+t*4.2+math.sin(i)*3));xx=cx+math.sin(i*1.7+t*2.2)*(6+26*q)
        if w>3:cv2.ellipse(ov,(int(xx),int(y)),(int(w),int(2+6*q)),0,0,360,(196,206,226),-1,cv2.LINE_AA)
    return cv2.addWeighted(ov,.36,im,.64,0)
def spc(t):
    im=space.copy();s=t-27.4;cx,cy=540,830;R0=434.;tilt=.36;rot=-.22;z=1+.05*sm(0,12,s)
    br=sm(.9,2.2,s);th0=-.55-.16*s
    def P(r,th):
        x=r*np.cos(th);y=r*np.sin(th)*tilt;return cx+z*(x*math.cos(rot)-y*math.sin(rot)),cy+z*(x*math.sin(rot)+y*math.cos(rot))
    e=max(0,s-.9);spr=min(3.2,.03*e+.105*e**1.75)
    th=th0+pu*spr+.0;r=R0+pr*(4+26*sm(.9,5,s))
    px,py=P(r,th);k=41*z*(1-.86*sm(1,4.5,s));px=px+pj[:,0]*k*.55;py=py+pj[:,1]*k*.55
    def dots(mask):
        if br<=0:return
        xi=px[mask].astype(int);yi=py[mask].astype(int);b=(pb[mask]*235*br)[:,None]*np.array([1,.93,.82]);q=ps[mask]
        for dx,dy,lim in((0,0,1),(1,0,.7),(0,1,.7),(1,1,.45),(2,0,.12),(2,1,.12),(0,2,.12),(1,2,.12)):
            u=q<lim;x_=np.clip(xi[u]+dx,0,W-1);y_=np.clip(yi[u]+dy,0,H-1);im[y_,x_]=np.maximum(im[y_,x_],b[u].astype(np.uint8))
    back=np.sin(th)<0;dots(back)
    mx,my=P(R0,th0);d=int(84*z);mk=1-sm(1.0,1.9,s)
    def mo():
        if mk>0:
            jit=4*sm(0,1,s);blend(im,cv2.resize(MO,(d,d),interpolation=3),cv2.resize(MA,(d,d),interpolation=3),mx-d/2+jit*math.sin(t*61),my-d/2+jit*math.cos(t*53),mk)
    if math.sin(th0)<0:mo()
    n=int(EN*z);G=cv2.resize(g,(n*2,n*2))[...,None]*np.array([30,70,150],np.float32)*.5;a,b=cx-n,cy-n
    im[b:b+2*n,a:a+2*n]=np.minimum(255,im[b:b+2*n,a:a+2*n]+G).astype(np.uint8)
    blend(im,cv2.resize(EA,(n,n)),cv2.resize(EAa,(n,n)),cx-n/2,cy-n/2)
    dots(~back)
    if math.sin(th0)>=0:mo()
    return im
def frame(t):
    if t<27.2:im=coast(t)
    elif t<27.7:im=cv2.addWeighted(coast(t),1-sm(27.2,27.7,t),spc(t),sm(27.2,27.7,t),0)
    else:im=spc(t)
    if 3.2<t<27.3:
        k=sm(3.2,3.6,t)*(1-sm(26.9,27.3,t));m=mult(t)
        for j,(l,v) in enumerate(((LB[0],fmt(round(384400/m,-2) if m<20.8 else 18400)+' km'),(LB[1],'×'+fmt(m**3+.02 if m<20.8 else 9100)))):
            c=290 if j==0 else 770;n=num(v);blend(im,*l,c-l[1].shape[1]/2,205,k);blend(im,*n,c-n[1].shape[1]/2,250,k)
    for c,s in zip(CAP,CS):
        if c[0]<=t<c[1]:
            k=(1 if c[0]==0 else sm(c[0],c[0]+.25,t))*(1 if c[1]>40 else 1-sm(c[1]-.2,c[1],t))
            blend(im,*s,540-s[1].shape[1]/2,1410-s[1].shape[0]/2+18*(1-k),k)
    return im
if __name__=='__main__':
    if sys.argv[1]=='s':
        ts=[.5,5,10,15,20.5,25.5,29.2,32,37.5];sh=[cv2.resize(frame(t),(432,768),interpolation=3) for t in ts]
        Image.fromarray(np.vstack([np.hstack(sh[:5]),np.hstack(sh[5:]+[sh[0]*0])])).save('s.png')
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {o}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close();sys.exit(p.wait())
