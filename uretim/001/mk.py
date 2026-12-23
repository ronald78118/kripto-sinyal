import sys,subprocess,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from sp import *
FP='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
import os
if not os.path.exists(FM):FM=FP
WH=(255,255,255,255);YE=(255,212,92,255)
def text(L,size,cols,fp=FP,sh=9):
    f=ImageFont.truetype(fp,size);d=ImageDraw.Draw(Image.new('L',(1,1)));lh=int(size*1.24);w=int(max(d.textlength(l,f) for l in L))+100;h=lh*len(L)+90
    m=Image.new('L',(w,h),0);dm=ImageDraw.Draw(m);im=Image.new('RGB',(w,h));dd=ImageDraw.Draw(im)
    for i,l in enumerate(L):
        q=(w/2,45+i*lh+lh/2);dm.text(q,l,font=f,fill=255,anchor='mm');dd.rectangle((0,45+i*lh,w,45+i*lh+lh),fill=cols[i%len(cols)][:3])
    t=np.array(m).astype(np.float32)/255;s=np.array(m.filter(ImageFilter.GaussianBlur(sh))).astype(np.float32)/255;s=np.clip(s*1.7,0,.8);s=np.maximum(s,np.array(m.filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32)/255*.75)
    a=t+s*(1-t);c=np.array(im).astype(np.float32)*(t/np.maximum(a,1e-4))[...,None];return c,a
CAP=[(0,3.35,['YA AY','YAKLAŞSAYDI?'],104,[WH,YE]),(3.6,7.9,['Bugün Ay bizden','384.400 km uzakta'],62,[WH,YE]),(8.2,12.3,['Yarı mesafede gelgitler','8 kat güçlenirdi'],62,[WH,YE]),
(12.6,17.2,['Çeyreğinde 64 kat:','kıyıları su basardı'],62,[YE,WH]),(17.5,22.2,['Onda birinde gökte','10 kat büyük görünürdü'],62,[WH,YE]),(22.6,27.3,['18.000 km civarında ise','geri dönüş yok'],62,[WH,YE]),
(27.6,30.8,["Dünya'nın çekimi","Ay'ı parçalardı"],62,[WH,YE]),(31.1,35.2,['Kalan parçalardan',"Dünya'nın halkaları oluşurdu"],58,[WH,YE]),(35.6,40.1,['Sırada hangi','"Ya ... olsaydı?" var?'],66,[WH,YE])]
CS=[text(c[2],c[3],c[4]) for c in CAP];TAG=text(['Kurgu senaryo  |  Fotoğraf: NASA'],28,[(225,228,235,255)],FM,5)
KEY=[(0,1),(8,1),(9.4,2),(12.4,2),(13.8,4),(17.2,4),(19,10),(40,10)]
def mult(t):
    for (a,x),(b,y) in zip(KEY,KEY[1:]):
        if t<=b:return math.exp(math.log(x)+(math.log(y)-math.log(x))*sm(a,b,t))
    return 10
sea=subprocess.Popen(['./sea'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def ocean(t):
    if t<4:D,cy,S,tt=966*(1+.006*t),730-22*t,1.7,t+30
    else:m=mult(t);D,cy,S,tt=46*m,690-3*(t-8),1+.5*sm(9,11,t)+.9*sm(13,15.5,t)+.5*sm(18,21,t),t
    sea.stdin.write(f'{tt} {D} {cy} {S} 0\n'.encode());sea.stdin.flush();return np.frombuffer(sea.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy()
TR=photo('Moon - Lunar Terrain/Moon - Lunar Terrain.jpg',1.0,28);FS=photo('Moon - Lunar Far Side/Moon - Lunar Far Side.jpg')
def moonph(u,i):
    n=int(860+42*u);im=np.zeros((H,W,3),np.float32);put(im,cv2.resize(M,(n,n),interpolation=cv2.INTER_AREA)*.95,disk(n),540-n/2,790-n/2);return grain(im,i)
cache={}
def base(t,i):
    if t<3.4:return ocean(t)
    if t<8:return moonph(t-3.4,i)
    if t<22.4:return ocean(t)
    if t<25:u=t-22.4;return pan(TR,2050-60*u,1420-45*u,1560-40*u,0,i,2)
    if t<27.4:u=t-25;return pan(FS,1500+40*u,1480,1400-70*u,8+u,i,3)
    if t<31:return brk(t-27.4,i)
    return ring(t-31,i,fill=min(1,.12+.9*sm(-.4,3.2,t-31)))
def frame(i):
    t=i/30;im=base(t,i)
    if 3.5<t<8:put(im,*TAG,540-TAG[1].shape[1]/2,185,sm(3.5,4,t)*(1-sm(7.6,8,t)))
    if 8<t<22.4:
        k='{:,} km'.format(int(round(384400/mult(t),-2))).replace(',','.')
        if k not in cache:cache[k]=text([k],52,[WH],FP,8)
        q=cache[k];put(im,*q,540-q[1].shape[1]/2,195,sm(8,8.4,t)*(1-sm(22,22.4,t)))
    for c,s in zip(CAP,CS):
        if c[0]<=t<c[1]:k=(1 if c[0]==0 else sm(c[0],c[0]+.35,t))*(1 if c[1]>40 else 1-sm(c[1]-.25,c[1],t));put(im,*s,540-s[1].shape[1]/2,1440-s[1].shape[0]/2,k)
    return im
if sys.argv[1]=='s':
    a=[cv2.resize(frame(int(t*30)),(400,711),interpolation=3) for t in (0,2.5,6,11,16,21,23.5,26.5,28.7,29.5,30.8,32,34.5,38)];cv2.imwrite('f.jpg',np.vstack([np.hstack(a[:7]),np.hstack(a[7:])])[...,::-1])
else:
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 19 -maxrate 14M -bufsize 20M -preset veryfast -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {o}'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i).tobytes())
    p.stdin.close();r=p.wait();sea.stdin.close();sys.exit(r)
