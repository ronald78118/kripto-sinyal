// Fotogerceekci col sahneleri: yukseklik haritasi + sutun bazli isin yurutme. gcc -O3 -march=native -ffast-math -shared -fPIC
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define N 4096
#define M (N-1)
typedef float f;
static f HM[N*N],SH[N*N],AO[N*N],CR[N*N],NT[1024*1024];
static const f CELL=.6f;
static inline f cl(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline f ss(f a,f b,f x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static unsigned hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline f hf(int x,int y,int s){return (hs(x,y,s)&0xffffff)/16777216.f;}
static f vn(f x,f y,int per,int s){int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);
#define P(a) (((a)%per+per)%per)
 f a=hf(P(i),P(j),s),b=hf(P(i+1),P(j),s),c=hf(P(i),P(j+1),s),d=hf(P(i+1),P(j+1),s);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;}
static f prof(f x){x-=floorf(x);const f k=.70f;if(x<k){f s=x/k;return s*s*(1.55f-.55f*s);}f s=(x-k)/(1-k);return s<.86f?1-s*1.07f:(1-.86f*1.07f)*(1-ss(.86f,1,s));}
static inline f bil(const f*T,f x,f y){int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;int a=i&M,b=(i+1)&M,c=(j&M)*N,d=((j+1)&M)*N;f p=T[c+a],q=T[c+b],r=T[d+a],s=T[d+b];return p+(q-p)*u+(r-p)*v+(p-q-r+s)*u*v;}
static inline f nz(f x,f y){int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;int a=i&1023,b=(i+1)&1023,c=(j&1023)*1024,d=((j+1)&1023)*1024;u=u*u*(3-2*u);v=v*v*(3-2*v);return NT[c+a]*(1-u)*(1-v)+NT[c+b]*u*(1-v)+NT[d+a]*(1-u)*v+NT[d+b]*u*v;}
static inline f fbm(f x,f y,int o){f s=0,a=.5f;for(int k=0;k<o;k++){s+=a*nz(x,y);x=x*2.03f+17.3f;y=y*2.03f+9.1f;a*=.5f;}return s;}
static f H(f x,f y){return bil(HM,x/CELL,y/CELL);}
f yuk(f x,f y){return H(x,y);}
// amp: kum tepesi yuksekligi
void kur(int seed,f amp){f L=N*CELL;for(int i=0;i<1024*1024;i++)NT[i]=hf(i&1023,i>>10,77);
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){f x=i/(f)N,y=j/(f)N;
  f w=1.15f*vn(x*6,y*6,6,seed)+.42f*vn(x*15,y*15,15,seed+1)+.07f*vn(x*48,y*48,48,seed+2);
  f a=.28f+.95f*ss(.18f,.85f,vn(x*8,y*8,8,seed+3));
  f h=amp*a*prof(x*9+w);
  f w2=1.3f*vn(x*20,y*20,20,seed+4)+.25f*vn(x*60,y*60,60,seed+8);f a2=ss(.25f,.8f,vn(x*17,y*17,17,seed+5));
  h+=amp*.17f*a2*prof(x*34+y*4+w2);
  h+=amp*.45f*vn(x*4,y*4,4,seed+6)+.35f*vn(x*300,y*300,300,seed+7);HM[j*N+i]=h;}}
void pisir(f sx,f sy,f sz,f soft){ // gunes yonu: golge (kaba yurume), ortam kapanmasi, sirt haritasi
 f l=sqrtf(sx*sx+sy*sy);f dx=sx/l,dy=sy/l,tn=sz/l;
 for(int j=0;j<N;j+=2)for(int i=0;i<N;i+=2){f h=HM[j*N+i]+.25f;f mn=1;for(f t=2;t<620;t*=1.035f,t+=.7f){f q=HM[(((int)(j+dy*t))&M)*N+(((int)(i+dx*t))&M)];f d=(h+tn*t*CELL-q)/(t*CELL*soft);if(d<mn){mn=d;if(mn<-1)break;}}
  f v=ss(-1,1,mn);SH[j*N+i]=v;}
 for(int j=0;j<N;j+=2)for(int i=1;i<N;i+=2)SH[j*N+i]=.5f*(SH[j*N+i-1]+SH[j*N+((i+1)&M)]);
 for(int j=1;j<N;j+=2)for(int i=0;i<N;i++)SH[j*N+i]=.5f*(SH[(j-1)*N+i]+SH[((j+1)&M)*N+i]);
 int R[3]={6,24,70};for(int j=0;j<N;j++)for(int i=0;i<N;i++){f h=HM[j*N+i],o=0;for(int k=0;k<3;k++){int r=R[k];f s=0;for(int q=0;q<4;q++){int a=(q==0)*r-(q==1)*r,b=(q==2)*r-(q==3)*r;s+=HM[((j+b)&M)*N+((i+a)&M)];}o+=(s*.25f-h)/(r*CELL);}
  AO[j*N+i]=cl(1-o*.75f,.35f,1.15f);f c=(h-.5f*(HM[j*N+((i+5)&M)]+HM[j*N+((i-5)&M)]))/(5*CELL);CR[j*N+i]=ss(.05f,.22f,c);}}
typedef struct{f px,py,pz,yaw,foc,hor;f sx,sy,sz;f sun[3],sky[3],hz[3],hs[3],zen[3],alb[3];f dust,ruz,t,grit,sr,stars,frost;f fl[3],flg;}K;
// bina: x,y,yarim en,yarim boy,tepe,tohum
static int tower(const f*B,int nb,f ox,f oy,f oz,f dx,f dy,f dz,f*zt,f*n,int*id){int hit=0;for(int b=0;b<nb;b++){const f*q=B+6*b;f x0=(q[0]-q[2]-ox)/dx,x1=(q[0]+q[2]-ox)/dx,y0=(q[1]-q[3]-oy)/dy,y1=(q[1]+q[3]-oy)/dy;f xa=fminf(x0,x1),xb=fmaxf(x0,x1),ya=fminf(y0,y1),yb=fmaxf(y0,y1);f zt1=(q[4]-oz)/dz;f za=-1e9,zb=1e9;if(dz>0)zb=zt1;else za=zt1;
  f a=fmaxf(fmaxf(xa,ya),za),c=fminf(fminf(xb,yb),zb);if(a<c&&a>1&&a<*zt){*zt=a;*id=b;hit=1;n[0]=n[1]=n[2]=0;if(a==xa)n[0]=dx>0?-1:1;else if(a==ya)n[1]=dy>0?-1:1;else n[2]=1;}}return hit;}
void ciz(const K*k,const f*B,int nb,int W,int Hh,f*out,f*dep){
 f cy=cosf(k->yaw),sy=sinf(k->yaw);
 for(int X=0;X<W;X++){f la=(X+.5f-W*.5f)/k->foc;f dx=cy-sy*la,dy=sy+cy*la;f dl=sqrtf(1+la*la);
  f z=.6f,zp=.6f;int sky=0;
  for(int Y=Hh-1;Y>=0;Y--){f sl=(k->hor-(Y+.5f))/k->foc;f z0=z;
   if(!sky){f h=k->pz+sl*z,g=H(k->px+dx*z,k->py+dy*z);f lo=z;while(h>g){lo=z;z+=fmaxf(.12f,fminf(z*.0035f+(h-g)*.22f,6));if(z>5200||(sl>0&&h>k->pz+400)){sky=1;break;}h=k->pz+sl*z;g=H(k->px+dx*z,k->py+dy*z);}
    if(!sky&&z>lo){f a=lo,b=z;for(int q=0;q<7;q++){f m=.5f*(a+b);if(k->pz+sl*m>H(k->px+dx*m,k->py+dy*m))a=m;else b=m;}z=b;}
    }
   f vl=sqrtf(dl*dl+sl*sl);f vx=dx/vl,vy=dy/vl,vz=sl/vl;f mu=vx*k->sx+vy*k->sy+vz*k->sz;
   f g1=powf(fmaxf(0,mu),7)*.45f+powf(fmaxf(0,mu),60)*.55f+powf(fmaxf(0,mu),600)*.5f;f hc[3];for(int q=0;q<3;q++)hc[q]=k->hz[q]+(k->hs[q])*g1;
   f c[3];f zz=sky?1e9:z;f tn[3];int id=0;f tz=zz;int tw=nb&&tower(B,nb,k->px,k->py,k->pz,dx,dy,sl==0?1e-6f:sl,&tz,tn,&id);
   if(tw){zz=tz;f x=k->px+dx*tz,y=k->py+dy*tz,h=k->pz+sl*tz;const f*q=B+6*id;f u=tn[0]!=0?y-q[1]:x-q[0];f sd=q[5];
f r1=hf((int)sd,3,9),r2=hf((int)sd,5,9);f gw=2.6f+3.5f*r1,gh=3.6f+(r2>.5f?0:7.f*r2);f fx=u/gw,fy=h/gh;int ix=floorf(fx),iy=floorf(fy);f ax=fx-ix,ay=fy-iy;f fw=tz/k->foc/gw;f e=fmaxf(.05f,fw);
     f wn=ss(.12f-e,.12f+e,ax)*(1-ss(.88f-e,.88f+e,ax))*(r1>.6f?1:ss(.2f-e,.2f+e,ay)*(1-ss(.86f-e,.86f+e,ay)));f rnd=hf(ix+900,iy+900,(int)sd);wn*=(.35f+.65f*rnd)*(1-ss(.35f,1.f,fw))*.8f+.25f*ss(.35f,1.f,fw);
     f cr=fbm(u*.045f+sd*3,h*.045f+sd,4);if(cr>.62f)wn=1;
     f wear=fbm(u*.05f+sd*7,h*.035f,5);f col=(.30f+.25f*wear)*(1-.72f*wn);col*=.75f+.5f*fbm(u*.6f+sd,h*.05f,4);
     f g0=H(x,y);f up=ss(0,45,h-g0);col=col*(.55f+.45f*up)+.12f*(1-up);
     f nl=fmaxf(0,tn[0]*k->sx+tn[1]*k->sy+tn[2]*k->sz);f gl=wn*(rnd>.8f)*powf(fmaxf(0,mu),3)*.0f;
     for(int p=0;p<3;p++){f al=k->alb[p]*.55f+.15f;c[p]=col*al*2.f*(k->sun[p]*nl+k->sky[p]*(.55f+.3f*tn[2]))+gl;}}
   else if(!sky){f x=k->px+dx*z,y=k->py+dy*z,h=k->pz+sl*z;f e=fmaxf(.75f,z*.0011f);f nx=(H(x-e,y)-H(x+e,y))/(2*e),ny=(H(x,y-e)-H(x,y+e))/(2*e);
     f slp=sqrtf(nx*nx+ny*ny);f px=z/k->foc; // piksel boyu
     f rf=1-ss(.02f,.11f,px*fminf(4,vl/fmaxf(.05f,-sl+.05f))*.25f);f face=1-ss(.42f,.58f,slp);
     if(rf>0){f wv=x*5.6f+y*1.1f+5.5f*fbm(x*.23f,y*.10f,3)+1.6f*nz(x*.8f,y*.35f);f s=sinf(wv),cc=cosf(wv);f am=.17f*rf*face*(.35f+.9f*nz(x*.05f,y*.04f+7));nx-=am*(cc+.45f*cosf(2*wv+.6f));ny-=am*.25f*cc;(void)s;}
     f r2=1-ss(.3f,1.6f,px);if(r2>0){f a=fbm(x*.55f,y*.22f,3),b=fbm(x*.55f+.12f,y*.22f,3),d=fbm(x*.55f,y*.22f+.12f,3);nx-=(b-a)*1.1f*r2;ny-=(d-a)*.8f*r2;}
     f nn=1/sqrtf(1+nx*nx+ny*ny);nx*=nn;ny*=nn;f nl=nx*k->sx+ny*k->sy+nn*k->sz;f sh=bil(SH,x/CELL,y/CELL),ao=bil(AO,x/CELL,y/CELL);
     f nv=fmaxf(.02f,-(nx*vx+ny*vy+nn*vz));f d=fmaxf(0,nl);d=d*(.75f+.25f/(.35f+nv+d)*.9f);
     f hx=k->sx-vx,hy=k->sy-vy,hz2=k->sz-vz;f hl=1/sqrtf(hx*hx+hy*hy+hz2*hz2);f nh=fmaxf(0,(nx*hx+ny*hy+nn*hz2)*hl);f sp=powf(nh,14)*powf(1-nv,3)*.55f+powf(nh,90)*.12f;
     f va=.80f+.42f*fbm(x*.011f,y*.007f+3,4);f gr=1;if(px<.03f){gr=1+(hf((int)floorf(x*90),(int)floorf(y*90),5)-.5f)*.35f*(1-ss(.006f,.03f,px));}
     f fr=k->frost*ss(.35f,.75f,fbm(x*.09f,y*.03f,5)*.75f+nn*.35f);
     f bo=fmaxf(0,.5f-.5f*nl)*.10f;
     for(int p=0;p<3;p++){f al=k->alb[p]*va*gr;al=al*(1-fr)+fr*.75f;c[p]=al*(k->sun[p]*(d*sh+bo)+k->sky[p]*ao*(.55f+.45f*nn))+k->sun[p]*sp*sh*(.5f+.8f*fr)*.6f;}
     if(k->flg>0){f qx=x-k->fl[0],qy=y-k->fl[1],qz=h+0-k->fl[2];f r3=qx*qx+qy*qy+qz*qz;f l=fmaxf(0,-(nx*qx+ny*qy+nn*qz)/sqrtf(r3)+.15f);f a=k->flg*l/(1.2f+r3);c[0]+=a*k->alb[0]*1.f;c[1]+=a*k->alb[1]*.62f;c[2]+=a*k->alb[2]*.28f;}
     // yerde suruklenen kum
     f st=fbm((x-k->t*7.5f)*.05f,(y-k->t*.8f)*.35f,4);f sv=fbm((x-k->t*13)*.13f,(y-k->t*1.5f)*.9f+40,3);f a=.55f*k->grit*ss(.40f,.85f,st*.75f+sv*.28f)*ss(2,40,z)*.75f*fminf(1,vl*.25f/fmaxf(.03f,nv)*.35f+.2f);a=cl(a,0,.85f);
     f lt=.35f+.65f*sh;for(int p=0;p<3;p++)c[p]=c[p]*(1-a)+a*(hc[p]*.8f*lt+k->alb[p]*k->sun[p]*.20f*lt);
   }else{f el=fmaxf(0,vz);f q=1-expf(-el*k->ruz);for(int p=0;p<3;p++)c[p]=hc[p]*(1-q)+(k->zen[p]+k->hs[p]*g1*.30f)*q;
     if(k->sr>0){f a=acosf(cl(mu,-1,1));f d=1-ss(k->sr*.985f,k->sr*1.015f,a);f lb=1-.45f*powf(a/k->sr,4);f be=1-.45f*expf(-el*26);if(d>0)for(int p=0;p<3;p++)c[p]+=d*lb*be*k->sun[p]*(p==0?1.15f:p==1?.92f:.62f)*1.5f;}
     f bn=fbm(atan2f(vy,vx)*9,el*55,5);f cs=ss(.42f,.75f,bn)*expf(-el*5)*.16f;for(int p=0;p<3;p++)c[p]=c[p]*(1-cs*.6f)+cs*hc[p]*1.2f;}
   if(zz<1e8){f hh=k->pz+sl*zz;f dn=k->dust*(expf(-fmaxf(-20,hh-k->pz+10)/55)*.75f+.45f);f T=expf(-zz*vl*dn);f sv=.86f+.3f*fbm(zz*.004f+k->t*.03f,X*.002f+hh*.01f,3);for(int p=0;p<3;p++)c[p]=c[p]*T+hc[p]*(1-T)*sv;}
   f*o=out+3*(Y*W+X);o[0]=c[0];o[1]=c[1];o[2]=c[2];dep[Y*W+X]=zz;}}}
// firtina duvari: hacimsel bulut (W x H, yari cozunurluk). cikti rgba
static inline f n3(f x,f y,f z){int k=floorf(z);f w=z-k;w=w*w*(3-2*w);f a=nz(x+k*37.17f,y+k*91.7f),b=nz(x+(k+1)*37.17f,y+(k+1)*91.7f);return a+(b-a)*w;}
#define VN 128
static f*VT;static f wor(f x,f y,f z,int n,int s){int i=floorf(x),j=floorf(y),k=floorf(z);f m=9;for(int c=-1;c<2;c++)for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int I=(i+a+n)%n,J=(j+b+n)%n,Q=(k+c+n)%n;int h=I+J*57+Q*3251;f u=i+a+hf(h,1,s)-x,v=j+b+hf(h,2,s)-y,w=k+c+hf(h,3,s)-z;f d=u*u+v*v+w*w;if(d<m)m=d;}return 1-fminf(1,sqrtf(m));}
void hacim(){VT=malloc(4*VN*VN*VN);for(int k=0;k<VN;k++)for(int j=0;j<VN;j++)for(int i=0;i<VN;i++){f x=i/(f)VN,y=j/(f)VN,z=k/(f)VN;VT[(k*VN+j)*VN+i]=.58f*wor(x*4,y*4,z*4,4,1)+.27f*wor(x*9,y*9,z*9,9,2)+.15f*wor(x*20,y*20,z*20,20,3);}}
static inline f v3(f x,f y,f z){x*=VN;y*=VN;z*=VN;int i=floorf(x),j=floorf(y),k=floorf(z);f u=x-i,v=y-j,w=z-k;const int m=VN-1;int i0=i&m,i1=(i+1)&m,j0=(j&m)*VN,j1=((j+1)&m)*VN,k0=(k&m)*VN*VN,k1=((k+1)&m)*VN*VN;
#define A3(q,r,c) VT[c+r+q]
 f a=A3(i0,j0,k0)*(1-u)+A3(i1,j0,k0)*u,b=A3(i0,j1,k0)*(1-u)+A3(i1,j1,k0)*u,c=A3(i0,j0,k1)*(1-u)+A3(i1,j0,k1)*u,d=A3(i0,j1,k1)*(1-u)+A3(i1,j1,k1)*u;a+=(b-a)*v;c+=(d-c)*v;return a+(c-a)*w;}
static f den(f x,f y,f z,f t,f R){
 f X=.80f*x+.60f*z,Z=-.60f*x+.80f*z;f a=v3(X*.62f,y*.70f-t*.018f,Z*.62f+t*.012f),b=v3(X*1.9f+.3f,y*2.0f-t*.05f,Z*1.9f+t*.02f);
 f n=a*.78f+b*.22f;f lo=nz(x*1.1f+4,3.5f),l2=nz(x*2.7f+9,8.2f);f top=1.35f+.75f*lo+.25f*l2;f u=cl(y/top,0,1);
 f front=.30f-.42f*sinf(u*3.0f)+.28f*nz(x*.9f+2,y*.9f+9)+.9f*powf(u,6);f e=fminf(z-front,(top-y)*.8f);return cl((e+(n-.56f)*1.25f)*9.f,0,9);}
void firtina(int W,int Hh,f t,f foc,f hor,f dist,f ox,const f*L,const f*sun,const f*amb,const f*alb,f*out){
 for(int Y=0;Y<Hh;Y++)for(int X=0;X<W;X++){f*o=out+4*(Y*W+X);f la=(X+.5f-W*.5f)/foc,sl=(hor-Y-.5f)/foc;f T=1,c[3]={0,0,0};if(sl>-.06f){f jt=hf(X,Y,(int)(t*30));
  for(int s=0;s<46&&T>.02f;s++){f z=-.75f+(s+jt)*.05f;f d=dist+z;f x=ox+la*d,y=sl*d;if(y>3.1f)break;f r=den(x,y,z,t,0);if(r>.01f){f q=0;for(int m=1;m<=4;m++){f e=.055f*m*m*.6f;q+=den(x+L[0]*e,y+L[1]*e,z+L[2]*e,t,0)*.05f*(m*1.2f-.6f);}f li=expf(-q*1.9f)*.85f+expf(-q*.35f)*.15f;f a=1-expf(-r*.05f*4.5f);f ab=.35f+.65f*cl(y/1.6f,0,1);for(int p=0;p<3;p++)c[p]+=T*a*alb[p]*(sun[p]*li+amb[p]*ab);T*=1-a;}}}
  o[0]=c[0];o[1]=c[1];o[2]=c[2];o[3]=1-T;}}

// sirtlardan savrulan kum: derinlik kenarlarindan yukari yumusak perde (im uzerine)
void savur(const K*k,int W,int Hh,f*im,const f*dep,f g){
 f*E=calloc(W*Hh,4),*Z=calloc(W*Hh,4),*t1=calloc(W*Hh,4);f cy=cosf(k->yaw),sy=sinf(k->yaw);
 for(int X=0;X<W;X++){f m=0,zc=0;for(int Y=Hh-2;Y>=0;Y--){f a=dep[(Y+1)*W+X],b=dep[Y*W+X];f sc=k->foc*(1.3f+a*.007f)/a;
   if(m>0)m*=expf(-1/(k->foc*(1.3f+zc*.007f)/zc));
   if(b-a>fmaxf(8,a*.06f)&&a>16&&a<3000){f w=fminf(1,(b-a)/(a*.3f+20));if(w>m){m=w;zc=a;}}
   E[Y*W+X]=m;Z[Y*W+X]=zc*m;(void)sc;}}
 int R=W/45;for(int it=0;it<2;it++)for(int c=0;c<2;c++){f*q=c?Z:E;for(int Y=0;Y<Hh;Y++){f s=0;for(int i=-R;i<=R;i++)s+=q[Y*W+(i<0?0:i)];for(int X=0;X<W;X++){t1[Y*W+X]=s/(2*R+1);int l=X-R<0?0:X-R,r=X+R+1>=W?W-1:X+R+1;s+=q[Y*W+r]-q[Y*W+l];}}memcpy(q,t1,4*W*Hh);}
 for(int Y=0;Y<Hh;Y++)for(int X=0;X<W;X++){f e=E[Y*W+X];if(e<.01f)continue;f z=Z[Y*W+X]/e;if(dep[Y*W+X]<z*1.03f)continue;f la=(X+.5f-W*.5f)/k->foc,sl=(k->hor-Y-.5f)/k->foc;
  f ac=(k->py*cy-k->px*sy)+la*z,h=k->pz+sl*z;f sc=1.3f+z*.007f;f n=fbm(ac*.16f/sc-k->t*1.1f,h*.55f/sc+k->t*.3f+z*.002f,5);f lf=fbm(ac*.018f-k->t*.12f+5,z*.01f,3);
  f a=g*powf(e,.8f)*ss(.28f,.72f,n)*ss(.25f,.6f,lf)*expf(-z*k->dust*.8f);a=cl(a,0,.85f);
  f vx=cy-sy*la,vy=sy+cy*la,l=1/sqrtf(1+la*la+sl*sl);f mu=fmaxf(0,(vx*k->sx+vy*k->sy+sl*k->sz)*l);f g1=.35f*powf(mu,4)+.6f*powf(mu,30);
  f*o=im+3*(Y*W+X);for(int p=0;p<3;p++)o[p]=o[p]*(1-a)+a*(k->hz[p]*.9f+(k->hs[p]*.5f+k->sun[p]*.16f)*g1+k->sun[p]*k->alb[p]*.18f);}
 free(E);free(Z);free(t1);}
