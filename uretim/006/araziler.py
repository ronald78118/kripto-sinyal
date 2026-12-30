# Volkan arazileri: koni + damla asindirmasi + kraterden inen lav yollari
import numpy as np,cv2,math
import numba as nb
F=np.float32;N=2048
def _g(b,seed,o=8,g=.5):from_=__import__('dag');return from_.gur(N,b,seed,o,g)
def _asin(h,cell,n,seed,life=90):
    import sahne as s;q=np.ascontiguousarray((h/cell).astype(F));s.L.asindir(s.p(q),n,life,seed);return q*cell
_y,_x=np.mgrid[0:N,0:N].astype(F)
def lavyolu(h,bas,seed,adim=1400,gen=(2.2,4.5),dal=.004): # kraterden asagi akan kollar
    r=np.random.default_rng(seed);hb=cv2.GaussianBlur(h,(0,0),5.);gy,gx=np.gradient(hb);m=np.zeros((N,N),F);q=16
    st=[(x,y,1.,w) for x,y,w in bas]
    while st:
        x,y,e,w=st.pop();vx=vy=0.
        for i in range(adim):
            i0,j0=int(x),int(y)
            if not(4<i0<N-4 and 4<j0<N-4):break
            a,b=-gx[j0,i0],-gy[j0,i0];l=math.hypot(a,b)
            if l<1e-3*h.max()/100:break
            vx=vx*.80+a/l*.20+r.normal()*.045;vy=vy*.80+b/l*.20+r.normal()*.045;k=math.hypot(vx,vy)+1e-6;nx,ny=x+vx/k*1.2,y+vy/k*1.2;e*=.99935
            if e<.12:break
            W_=w*(.75+.5*math.sin(i*.021+w))*(.7+.5*e);cv2.line(m,(int(x*q),int(y*q)),(int(nx*q),int(ny*q)),float(e),max(1,int(round(W_))),cv2.LINE_AA,4);x,y=nx,ny
            if r.random()<dal and len(st)<14:st.append((x+r.normal()*3,y+r.normal()*3,e*.85,w*.7))
    return m
def isima(l):
    s=sum(cv2.GaussianBlur(l,(0,0),z)*g for z,g in((3,.5),(10,1.1),(30,1.6)));return s
def koni(seed,cell,yuk,R,kr,dagl=60,cx=N/2,cy=N/2,us=1.35,krd=.10,damla=260000):
    w=_g(5,seed,7,.5);dx,dy=_x-cx+w*26,_y-cy+_g(5,seed+1,7,.5)*26;r=np.hypot(dx,dy)*cell;a=np.arctan2(dy,dx);u=r/R
    pr=lambda v:yuk*np.exp(-1.75*np.maximum(v,1e-4)**1.12);h=pr(u);k=r/kr;rim=pr(kr/R);h=np.where(k<1,rim*(1-krd)+rim*krd*k**2.2,h)+rim*.016*np.exp(-((k-1)/.22)**2)*(1+.9*np.sin(a*2+seed)+.6*np.sin(a*5+1.7*seed))
    # isinsal yariklar: zirvede dar, eteklere dogru birlesip derinlesen sirt-vadi dokusu
    def ys(f1,f2,sd):
        q=np.random.default_rng(sd).random((64,512)).astype(F);U=((a/(2*np.pi)+.5)*f1+(w*.9+_g(20,sd+8,5,.5)*.16)*f1*.022)%512;V=np.log(np.maximum(u,.02))*f2+20;m=cv2.remap(q,U.astype(F),V.astype(F),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP);return 1-np.abs(m*2-1)*1.5
    dg=(ys(46,1.6,seed)*1.+ys(97,2.6,seed+1)*.55+ys(210,4.,seed+2)*.28);h=h-dg*yuk*.040*np.clip((k-1)*.8,0,1)*np.clip(1.35-u*.75,.12,1)
    h=h+_g(6,seed+3,9,.52)*dagl*np.clip(u*1.6,.15,1)+_g(64,seed+4,5,.55)*cell*1.1;h=_asin(h,cell,damla,seed,110);return cv2.GaussianBlur(h,(0,0),.7).astype(F)
def ates(): # 1: buyuk patlama, onde insanin durdugu tepe
    c=7.;h=koni(21,c,3300,3000,250,70);l=_g(64,3,3);ang=[-1.9,-1.62,-1.45,-1.15,-2.35,-.7];b=[(N/2+math.cos(a)*34,N/2+math.sin(a)*34,w) for a,w in zip(ang,(3.6,2.4,4.2,2.6,3.,2.4))];la=lavyolu(h,b,4);return dict(h=h,cell=c,damp=.9,lav=la,isi=isima(la))
def karli():h=koni(52,8.,3000,3300,190,40,damla=300000);return dict(h=h,cell=8.,damp=.8)
def ada(): # 8: denize ulasan lav, alcak genis ada
    c=5.;h=koni(77,c,1500,2300,170,45)-150;b=[(N/2+math.cos(a)*36,N/2+math.sin(a)*36,w) for a,w in((-1.75,3.4),(-1.5,5.),(-1.2,3.6),(-2.2,3.),(-.8,3.))];la=lavyolu(h,b,9,1800);return dict(h=h,cell=c,damp=.7,lav=la,isi=isima(la))
def koy():c=6.;h=koni(33,c,2500,2700,170,80,damla=300000);b=[(N/2+math.cos(-1.5)*30,N/2+math.sin(-1.5)*30,2.)];la=lavyolu(h,b,2,260,dal=.0);return dict(h=h,cell=c,damp=.8,lav=la*.8,isi=isima(la))
def krater(): # 6: krater ici, ortada lav golu (z=0)
    c=.8;dx,dy=(_x-N/2)*c,(_y-N/2)*c;w=_g(4,5,8,.55);r=np.hypot(dx,dy)*(1+.10*w)+_g(24,7,6,.55)*9;h=-14+np.interp(r,[0,205,222,300,330,470,520,820],[0,0,14,95,112,345,352,300]).astype(F);t=h/38.+_g(10,8,5)*.35;ter=(np.floor(t)+np.clip((t-np.floor(t))*2.6,0,1)-t)*38*.55;h=h+ter*np.clip((r-215)/40,0,1)*np.clip((h-5)/40,0,1)+_g(40,9,6,.55)*4.5*np.clip((r-210)/30,0,1);h=_asin(h,c,160000,5,70);return dict(h=cv2.GaussianBlur(h.astype(F),(0,0),.8),cell=c,damp=.25)
def ova():h=_g(3,51,8,.42)*7+_g(24,52,5,.5)*.7;return dict(h=h,cell=2.,damp=.04)
def sahil():h=(_y-N*.5)*2.*(-.045)+_g(6,61,8,.45)*2.2+_g(60,62,4,.5)*.25;return dict(h=h.astype(F),cell=2.,damp=.02)
AR=dict(ates=ates,karli=karli,ada=ada,koy=koy,krater=krater,ova=ova,sahil=sahil)
