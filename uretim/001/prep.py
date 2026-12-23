import numpy as np,cv2
P='/home/claude/g/n3d/Images and Textures/'
m=cv2.cvtColor(cv2.imread(P+'Moon/Moon.jpg'),cv2.COLOR_BGR2RGB)
g=cv2.GaussianBlur(m.max(2),(0,0),2);c=max(cv2.findContours((g>28).astype(np.uint8),0,1)[0],key=cv2.contourArea);(x,y),r=cv2.minEnclosingCircle(c);print('moon',x,y,r)
def disc(im,x,y,r,n):
    A=np.float32([[n/2/r,0,n/2-x*n/2/r],[0,n/2/r,n/2-y*n/2/r]]);return cv2.warpAffine(im,A,(n,n),flags=cv2.INTER_AREA if n<2*r else cv2.INTER_CUBIC)
M=disc(m,x,y,r-5,1600).astype(np.float32);gray=M.mean(2,keepdims=True);M=gray+(M-gray)*.35;M=np.clip((M-60)*1.35+45,0,255);M[...,2]*=.96;M[...,1]*=.965
o=np.dstack([M,np.full((1600,1600),255)]).astype(np.uint8);o.tofile('moon.raw')
e=cv2.cvtColor(cv2.imread(P+'Earth (B)/Earth (B).jpg'),cv2.COLOR_BGR2RGB)
g=cv2.GaussianBlur(e.max(2),(0,0),3);c=max(cv2.findContours((g>22).astype(np.uint8),0,1)[0],key=cv2.contourArea);(x,y),r=cv2.minEnclosingCircle(c);print('earth',x,y,r)
cv2.imwrite('earth.png',cv2.cvtColor(disc(e,x,y,r*1.04,1500),cv2.COLOR_RGB2BGR))
s=cv2.imread(P+'Tycho Star Map/Tycho Star Map.tif',0)
s=cv2.rotate(s,0)[500:500+1280,200:200+720];s=cv2.resize(s,(1080,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32);print('star',s.max(),np.percentile(s,99))
s=np.clip((s-np.percentile(s,99.0))*1.25,0,255).astype(np.uint8);s.tofile('star.raw')
r=np.random.default_rng(3);f=np.fft.fftfreq(1024);k=np.hypot(f[:,None]*.45,f[None])+1/1024;n=np.fft.ifft2(np.fft.fft2(r.normal(size=(1024,1024)))/k**1.55).real;n=(n-n.mean())/n.std();np.clip(128+n*52,0,255).astype(np.uint8).tofile('cloud.raw')
