# Akarsu asindirmasi (stream power, ortuk cozum) ile gercekci dag sirtlari ve vadiler. dag.uret(tohum,N,hucre,...)
import numpy as np,cv2,numba as nb,heapq
F=np.float32
@nb.njit(cache=True)
def sel(h,fix,rec,order,eps):
    n=h.shape[0];z=h.ravel();f=fix.ravel();N=n*n;done=np.zeros(N,np.uint8);q=[(z[0]*0-1e9,np.int64(-1))];q.pop()
    for i in range(N):
        if f[i]:heapq.heappush(q,(z[i],np.int64(i)));done[i]=1;rec[i]=i
    k=0
    while len(q):
        a,i=heapq.heappop(q);order[k]=i;k+=1;y=i//n;x=i%n
        for dy in range(-1,2):
            for dx in range(-1,2):
                if dx==0 and dy==0:continue
                j=((y+dy)%n)*n+(x+dx)%n
                if done[j]:continue
                done[j]=1;rec[j]=i
                if z[j]<=a:z[j]=a+eps
                heapq.heappush(q,(z[j],np.int64(j)))
@nb.njit(cache=True)
def adim(h,fix,U,K,dt,c,rec,order,tal):
    n=h.shape[0];z=h.ravel();u=U.ravel();f=fix.ravel();N=n*n;A=np.full(N,c*c);sq=2**.5
    # en dik inis yonu
    for i in range(N):
        if f[i]:continue
        y=i//n;x=i%n;b=0.;bj=rec[i]
        for dy in range(-1,2):
            for dx in range(-1,2):
                if dx==0 and dy==0:continue
                j=((y+dy)%n)*n+(x+dx)%n;s=(z[i]-z[j])/(c*(sq if dx*dy else 1.))
                if s>b:b=s;bj=j
        rec[i]=bj
    o=np.argsort(z)
    for k in range(N-1,-1,-1):
        i=o[k]
        if rec[i]!=i:A[rec[i]]+=A[i]
    for k in range(N):
        i=o[k]
        if f[i]:continue
        j=rec[i];d=c*(1. if (abs(i-j)==1 or abs(i-j)==n) else sq);g=K*A[i]**.45*dt/d;z[i]=(z[i]+u[i]*dt+g*z[j])/(1+g)
        m=z[j]+tal[i]*d
        if z[i]>m:z[i]=m
def gur(n,b,seed,o,g=.5):
    r=np.random.default_rng(seed);s=np.zeros((n,n),F);a=1.
    for i in range(o):
        if b>n:break
        q=np.pad(r.random((b,b)).astype(F),4,mode='wrap');k=n/b;s+=a*(cv2.warpAffine(q,np.array([[1/k,0,4],[0,1/k,4]],F),(n,n),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)*2-1);a*=g;b*=2
    return s
def uret(seed,N,cell,tepe=3000,vadi=.30,talus=(.75,1.35)):
    L=N*cell;h=None
    for n,st in((256,220),(512,70),(1024,28)):
        c=L/n;ur=gur(n,3,seed,6,.55);up=np.clip(.55+ur*.9,.05,None).astype(np.float64);w=gur(n,4,seed+1,4);fix=(w<np.quantile(w,vadi*.35)).astype(np.uint8)
        h=(gur(n,8,seed+2,8,.6)*20+30).astype(np.float64) if h is None else cv2.resize(h.astype(F),(n,n),interpolation=cv2.INTER_CUBIC).astype(np.float64)+gur(n,64,seed+n,5,.6)*c*.10
        tal=(talus[0]+(talus[1]-talus[0])*np.clip(.5+gur(n,8,seed+5,7,.65)*.9,0,1)).astype(np.float64).ravel();rec=np.zeros(n*n,np.int64);order=np.zeros(n*n,np.int64)
        h[fix>0]=np.minimum(h[fix>0],0)
        for k in range(st):
            if k%3==0:h=np.ascontiguousarray(h);sel(h,fix,rec,order,c*1e-4)
            adim(h,fix,up*.004,3.0e-6*8,2.0e4*(1 if n==256 else .5),c,rec,order,tal)
    h=cv2.resize(np.pad(h.astype(F),4,mode='wrap'),None,fx=N/1024,fy=N/1024,interpolation=cv2.INTER_CUBIC);o=4*N//1024;h=h[o:o+N,o:o+N];return h*tepe/np.percentile(h,99.9)
@nb.njit(cache=True)
def _birik(z,rec,order):
    N=z.size;A=np.ones(N)
    for k in range(N-1,-1,-1):
        i=order[k]
        if rec[i]!=i:A[rec[i]]+=A[i]
    return A
def akis(h): # sel dereleri: su toplama alani (0-1)
    n=h.shape[0];z=np.ascontiguousarray(h.astype(np.float64)+1e-3*np.random.default_rng(1).random(h.shape));fix=(z<=np.quantile(z,.02)).astype(np.uint8);rec=np.zeros(n*n,np.int64);o=np.zeros(n*n,np.int64);sel(z,fix,rec,o,1e-4);A=_birik(z.ravel(),rec,o).reshape(n,n)
    a=np.clip((np.log10(A)-1.75)/2.0,0,1).astype(F);return cv2.GaussianBlur(cv2.dilate(a,np.ones((2,2),np.uint8)),(0,0),.75)
