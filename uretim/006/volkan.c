// 006: Volkanlar. 005/yagmur.c cekirdegi + lav akintisi, lav golu, nokta isik, hacimsel kul sutunu.
// 005: 004/halka.c cekirdegi (gok, arazi, deniz, bina, uzay) + kapali firtina gogu, hacimsel firtina hucresi, sel dereleri, yagmur halkalari, hacimli canlilar.
// gcc -O3 -march=native -ffast-math -shared -fPIC -o volkan.so volkan.c -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
#define N 2048
#define M (N-1)
static f HM[N*N],SH[N*N],AO[N*N],FL[N*N],NT[1024*1024],DT[N*N];static f CELL=8,DAMP=1;
static inline f cl(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline f ss(f a,f b,f x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline f mx(f a,f b){return a>b?a:b;}static inline f mn(f a,f b){return a<b?a:b;}
static unsigned hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline f hf(int x,int y,int s){return (hs(x,y,s)&0xffffff)/16777216.f;}
static inline f nz(f x,f y){int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;int a=i&1023,b=(i+1)&1023,c=(j&1023)*1024,d=((j+1)&1023)*1024;u=u*u*(3-2*u);v=v*v*(3-2*v);return NT[c+a]*(1-u)*(1-v)+NT[c+b]*u*(1-v)+NT[d+a]*(1-u)*v+NT[d+b]*u*v;}
static inline f nzd(f x,f y,f*g){int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;int a=i&1023,b=(i+1)&1023,c=(j&1023)*1024,d=((j+1)&1023)*1024;f U=u*u*(3-2*u),Vv=v*v*(3-2*v);f A=NT[c+a],B=NT[c+b],C=NT[d+a],D=NT[d+b];g[0]=6*u*(1-u)*((B-A)*(1-Vv)+(D-C)*Vv);g[1]=6*v*(1-v)*((C-A)*(1-U)+(D-B)*U);return A+(B-A)*U+(C-A)*Vv+(A-B-C+D)*U*Vv;}
static inline f fbm(f x,f y,int o){f s=0,a=.5f;for(int k=0;k<o;k++){s+=a*nz(x,y);f X=x*1.62f-y*1.21f+17.3f;y=x*1.21f+y*1.62f+9.1f;x=X;a*=.5f;}return s;}
static inline f n3(f x,f y,f z){int k=floorf(z);f w=z-k;w=w*w*(3-2*w);f a=nz(x+k*37.17f,y+k*91.7f),b=nz(x+(k+1)*37.17f,y+(k+1)*91.7f);return a+(b-a)*w;}
static inline f f3(f x,f y,f z,int o){f s=0,a=.5f;for(int k=0;k<o;k++){s+=a*n3(x,y,z);x=x*2.03f+7.1f;y=y*2.03f+3.3f;z=z*2.03f+5.7f;a*=.5f;}return s;}
static inline f bil(const f*T,f x,f y){int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;int a=i&M,b=(i+1)&M,c=(j&M)*N,d=((j+1)&M)*N;f p=T[c+a],q=T[c+b],r=T[d+a],s=T[d+b];return p+(q-p)*u+(r-p)*v+(p-q-r+s)*u*v;}
static inline f cub(const f*T,f x,f y){ // yumusak (B-spline) yukseklik: yakin planda fasetleri giderir
 int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;f wx[4],wy[4];f U=1-u,Vv=1-v;wx[0]=U*U*U/6;wx[1]=(4-6*u*u+3*u*u*u)/6;wx[2]=(4-6*U*U+3*U*U*U)/6;wx[3]=u*u*u/6;wy[0]=Vv*Vv*Vv/6;wy[1]=(4-6*v*v+3*v*v*v)/6;wy[2]=(4-6*Vv*Vv+3*Vv*Vv*Vv)/6;wy[3]=v*v*v/6;
 f s=0;for(int b=0;b<4;b++){const f*q=T+((j+b-1)&M)*N;s+=wy[b]*(wx[0]*q[(i-1)&M]+wx[1]*q[i&M]+wx[2]*q[(i+1)&M]+wx[3]*q[(i+2)&M]);}return s;}
void tohum(){for(int i=0;i<1024*1024;i++)NT[i]=hf(i&1023,i>>10,77);}
static inline f det(f x,f y){f a=fbm(x*.022f,y*.022f,5)-.48f,b=fabsf(fbm(x*.045f+31,y*.045f,5)-.48f);return a*11.f-b*13.f+3;}
static inline f HD(f x,f y,f z){f h=z<CELL*260?cub(HM,x/CELL,y/CELL):bil(HM,x/CELL,y/CELL);if(DAMP>0&&z<2600)h+=DAMP*det(x,y)*(1-ss(1100,2600,z));return h;}
f yuk(f x,f y){return HD(x,y,1);}
void arazi(const f*h,f cell,f damp){memcpy(HM,h,sizeof HM);CELL=cell;DAMP=damp;}
// damla asindirmasi
void asindir(f*h,int drops,int life,int seed){unsigned s=seed*7919u+13;
#define RND ((s=s*1664525u+1013904223u),(s>>8)/16777216.f)
 for(int d=0;d<drops;d++){f x=RND*N,y=RND*N,dx=0,dy=0,sp=1,w=1,sed=0;for(int k=0;k<life;k++){int i=floorf(x),j=floorf(y);f u=x-i,v=y-j;int a=i&M,b=(i+1)&M,c=(j&M)*N,e=((j+1)&M)*N;f p=h[c+a],q=h[c+b],r=h[e+a],t=h[e+b];
   f gx=(q-p)*(1-v)+(t-r)*v,gy=(r-p)*(1-u)+(t-q)*u;f H0=p*(1-u)*(1-v)+q*u*(1-v)+r*(1-u)*v+t*u*v;dx=dx*.06f-gx*.94f;dy=dy*.06f-gy*.94f;f l=sqrtf(dx*dx+dy*dy);if(l<1e-7f)break;dx/=l;dy/=l;x+=dx;y+=dy;
   int i2=floorf(x),j2=floorf(y);f u2=x-i2,v2=y-j2;int a2=i2&M,b2=(i2+1)&M,c2=(j2&M)*N,e2=((j2+1)&M)*N;f H1=h[c2+a2]*(1-u2)*(1-v2)+h[c2+b2]*u2*(1-v2)+h[e2+a2]*(1-u2)*v2+h[e2+b2]*u2*v2;f dh=H1-H0;
   f cap=mx(-dh,.0008f)*sp*w*4.f;if(sed>cap||dh>0){f dep=dh>0?mn(dh,sed):(sed-cap)*.3f;sed-=dep;h[c+a]+=dep*(1-u)*(1-v);h[c+b]+=dep*u*(1-v);h[e+a]+=dep*(1-u)*v;h[e+b]+=dep*u*v;}
   else{f er=mn((cap-sed)*.3f,-dh);for(int m=-2;m<=2;m++)for(int n=-2;n<=2;n++){f wg=mx(0,2.4f-sqrtf((n-u)*(n-u)+(m-v)*(m-v)))/ 14.5f;h[((j+m)&M)*N+((i+n)&M)]-=er*wg;}sed+=er;}
   sp=sqrtf(mx(0,sp*sp-dh*4));w*=.985f;}}}
void pisir(f sx,f sy,f sz,f soft){f l=sqrtf(sx*sx+sy*sy)+1e-6f;f dx=sx/l,dy=sy/l,tn=sz/l;
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){f h=HM[j*N+i]+CELL*.08f;f m=1;for(f t=1.5;t<800;t*=1.05f,t+=.6f){f q=HM[(((int)(j+dy*t+.5f))&M)*N+(((int)(i+dx*t+.5f))&M)];f d=(h+tn*t*CELL-q)/(t*CELL*soft);if(d<m){m=d;if(m<-1)break;}}SH[j*N+i]=ss(-1,1,m);}
 int Rr[3]={3,11,36};for(int j=0;j<N;j++)for(int i=0;i<N;i++){f h=HM[j*N+i],o=0;for(int k=0;k<3;k++){int r=Rr[k];f s=0;for(int q=0;q<4;q++){int a=(q==0)*r-(q==1)*r,b=(q==2)*r-(q==3)*r;s+=HM[((j+b)&M)*N+((i+a)&M)];}o+=(s*.25f-h)/(r*CELL);}AO[j*N+i]=cl(1-o*.7f,.25f,1.15f);}}
// ---- gok: tek sacilma tablosu (Rayleigh+Mie+ozon), gunese gore azimut
#define LA 128
#define LE 160
typedef struct{f v[LA*LE*3];}LUT;
static const f BR[3]={5.8e-6f,13.5e-6f,33.1e-6f},BO[3]={.65e-6f,1.88e-6f,.085e-6f};
static void dep_(f r,f mu,f*o,f bm){f Rt=6460e3f;f b=r*mu;f L=-b+sqrtf(mx(0,b*b-r*r+Rt*Rt));f a=0,m=0,z=0;for(int i=0;i<14;i++){f t=(i+.5f)/14*L;f h=sqrtf(r*r+t*t+2*r*t*mu)-6360e3f;if(h<-20e3f){a=1e9;break;}h=mx(h,0);a+=expf(-h/8000)*L/14;m+=expf(-h/1200)*L/14;z+=mx(0,1-fabsf(h-25000)/15000)*L/14;}
 f dg=r*r*(1-mu*mu);if(mu<0&&dg<6352e3f*6352e3f)a=1e9;for(int p=0;p<3;p++)o[p]=BR[p]*a+bm*1.1f*m+BO[p]*z;}
void gok(LUT*T,f sel,f bm,f g){f sz=sinf(sel),sc=cosf(sel);for(int e=0;e<LE;e++)for(int a=0;a<LA;a++){f q=(f)e/(LE-1);f el=q*q*1.5708f;f az=a*3.14159f/(LA-1);f dz=sinf(el),dx=cosf(el)*cosf(az);f mu=dx*sc+dz*sz;f R0=6360.05e3f,Rt=6460e3f;f b=R0*dz;f L=-b+sqrtf(b*b-R0*R0+Rt*Rt);f od[3]={0,0,0},S[3]={0,0,0};f pr=.0597f*(1+mu*mu),pm=.1194f*(1-g*g)*(1+mu*mu)/((2+g*g)*powf(1+g*g-2*g*mu,1.5f));f tp=0;
  for(int i=0;i<40;i++){f w=(i+1)/40.f;f t1=w*w*L;f dt=t1-tp;f t=tp+dt*.5f;tp=t1;f x=dx*t,z=R0+dz*t,y=cosf(el)*sinf(az)*t;f r=sqrtf(x*x+y*y+z*z);f h=mx(0,r-6360e3f);f dr=expf(-h/8000)*dt,dm=expf(-h/1200)*dt,doz=mx(0,1-fabsf(h-25000)/15000)*dt;f ms=(x*sc+z*sz)/r;f o[3];dep_(r,ms,o,bm);
   for(int p=0;p<3;p++){f oo=BR[p]*dr+bm*1.1f*dm+BO[p]*doz;f tr=expf(-od[p]-oo*.5f-o[p]);f trm=expf(-(od[p]+oo*.5f)-mn(o[p],60)*.35f);S[p]+=tr*(BR[p]*dr*pr+bm*dm*pm)+.022f*trm*(BR[p]*dr+bm*dm*.6f);od[p]+=oo;}}
  for(int p=0;p<3;p++)T->v[(e*LA+a)*3+p]=S[p]*20;}}
static void lut(const LUT*T,f vx,f vy,f vz,f sx,f sy,f*c){f l=sqrtf(vx*vx+vy*vy)+1e-6f,m=sqrtf(sx*sx+sy*sy)+1e-6f;f az=acosf(cl((vx*sx+vy*sy)/(l*m),-1,1))/3.14159f*(LA-1);f e=sqrtf(asinf(cl(vz,0,1))/1.5708f)*(LE-1);int i=mn(az,LA-2),j=mn(e,LE-2);f u=az-i,v=e-j;for(int p=0;p<3;p++){const f*q=T->v+(j*LA+i)*3+p;c[p]=(q[0]*(1-u)+q[3]*u)*(1-v)+(q[LA*3]*(1-u)+q[LA*3+3]*u)*v;}}
// ---- halka
#define RN 16384
static f RP[RN+1],RT[RN+1],RCX[3][RN+1];static const f R0_=1.20f,R1_=2.30f; // birikimli
void halkakur(){double s=0,t=0,c[3]={0,0,0};for(int i=0;i<RN;i++){f r=R0_+(R1_-R0_)*(i+.5f)/RN;f n=0,a=.5f,fr=14;for(int k=0;k<9;k++){n+=a*nz(r*fr+k*13.7f,k*5.3f+.5f);fr*=2.07f;a*=.72f;}n=(n-.80f)*1.35f;
  f T=ss(1.235f,1.27f,r)*(.16f+.10f*n)+ss(1.50f,1.56f,r)*(1.25f+1.5f*n);T*=1-ss(1.945f,1.955f,r)*(1-ss(2.022f,2.034f,r))*.94f;if(r>2.03f)T=(.62f+.55f*n);T*=1-.95f*ss(.0065f,.0035f,fabsf(r-2.185f));T*=1-ss(2.262f,2.270f,r);if(fabsf(r-1.985f)<.006f)T+=.16f;T=mx(T,0);
  f al=.60f+.55f*n;f w=ss(1.3f,1.9f,r+n*.25f);RP[i]=s;RT[i]=t;s+=T*0+(1-expf(-T*1.6f))*al;t+=T;f col[3]={.98f,.80f+.07f*w,.60f+.17f*w};for(int p=0;p<3;p++){RCX[p][i]=c[p];c[p]+=(1-expf(-T*1.6f))*al*col[p];}}
 RP[RN]=s;RT[RN]=t;for(int p=0;p<3;p++)RCX[p][RN]=c[p];}
static inline f pre(const f*A,f x){x=cl(x,0,RN-.001f);int i=x;f u=x-i;return A[i]*(1-u)+A[i+1]*u;}
// P,d,S: Dunya ekseni takiminda; a: piksel acisi; c: renk, donus: optik kalinlik
static f halka(const f*P,const f*d,const f*S,f a,f*c,f*rr){c[0]=c[1]=c[2]=0;if(fabsf(d[2])<1e-7f)return 0;f t=-P[2]/d[2];if(t<=0)return 0;f X=P[0]+t*d[0],Y=P[1]+t*d[1];f r=sqrtf(X*X+Y*Y);*rr=t;if(r<R0_-.1f||r>R1_+.1f)return 0;
 f dr=t*a*(1+fabsf((X*d[0]+Y*d[1])/r)/fabsf(d[2]));dr=mx(dr,1e-5f);f k=RN/(R1_-R0_);f x0=(r-dr*.5f-R0_)*k,x1=(r+dr*.5f-R0_)*k;f iw=1/(x1-x0);f tau=(pre(RT,x1)-pre(RT,x0))*iw;if(tau<1e-4f)return 0;
 f s=X*S[0]+Y*S[1],sh=1;if(s<0){f qx=X-s*S[0],qy=Y-s*S[1],qz=-s*S[2];f D=sqrtf(qx*qx+qy*qy+qz*qz);sh=ss(1-.010f,1+.014f,D);}
 f same=(P[2]*S[2]>=0)?1:.42f;f mu=d[0]*S[0]+d[1]*S[1]+d[2]*S[2];f ph=.62f+.38f*mu*mu-.18f*mu; // arkadan aydinlik biraz daha parlak
 for(int p=0;p<3;p++)c[p]=(pre(RCX[p],x1)-pre(RCX[p],x0))*iw*same*ph*(sh+(1-sh)*(p==0?.020f:p==1?.013f:.016f));return tau;}
typedef struct{f px,py,pz,yaw,foc,hor,lat,t;f sun[3],key[3],keyc[3],amb[3];f sunI,sg,ringI,lutI,nlut;f night[3];f ext,exth,fog,fogh,cov,ch,cs,cwx,starI,sr;f rock[3],soil[3];f snow,snh,sea,wet,lit;f mode;}K;
static LUT TS,TN;static f*STAR;static int SW,SHh;
void yildiz(f*s,int w,int h){STAR=s;SW=w;SHh=h;}
void gokkur(f sel,f bm,f g,f sel2){gok(&TS,sel,bm,g);gok(&TN,sel2,4e-6f,.6f);}
static void ef(const K*k,const f*v,f*o){f c=cosf(k->lat),s=sinf(k->lat);o[0]=v[2]*c-v[1]*s;o[1]=v[0];o[2]=v[2]*s+v[1]*c;}
static void atm(f vz,f*T){f el=asinf(cl(vz,0,1))*57.3f;f m=1/(mx(vz,0)+.50572f*powf(el+6.08f,-1.6364f));T[0]=expf(-(.050f+.03f)*m);T[1]=expf(-(.112f+.03f)*m);T[2]=expf(-(.255f+.032f)*m);}
typedef struct{f on,t;f hz[3],zen[3],g[3],gaz,gel,gw,cs,con,cur,drift,fl[3],faz,fel,fw;f mud[3],rip,dere,hk;f lava,golet,pl[3],pc[3],pr;}FT_;static FT_ FT;static f EC[3]={1.9f,.62f,.13f};void ecol(f a,f b,f c){EC[0]=a;EC[1]=b;EC[2]=c;}void isima(const f*a){memcpy(DT,a,sizeof DT);}
static void kor(f T,f*o){T=cl(T,0,1.3f);o[0]=4.2f*powf(T,1.7f);o[1]=2.5f*powf(T,3.1f);o[2]=1.15f*powf(T,5.2f);}
static void vor(f x,f y,int s,f*F1,f*F2){int i=floorf(x),j=floorf(y);f a=9,b=9;for(int q=-1;q<2;q++)for(int p=-1;p<2;p++){f u=i+p+.12f+.76f*hf(i+p,j+q,s)-x,v=j+q+.12f+.76f*hf(i+p,j+q,s+7)-y;f d=u*u+v*v;if(d<a){b=a;a=d;}else if(d<b)b=d;}*F1=sqrtf(a);*F2=sqrtf(b);}
// lav golu: soguyan kabuk levhalari, aralarinda kor catlaklar
static void lavf(f x,f y,f t,f fp,f*o){f X=x+t*2.2f+9*(fbm(x*.03f,y*.03f+t*.05f,4)-.47f)+3*(fbm(x*.16f+9,y*.16f,3)-.44f),Y=y+t*.8f+9*(fbm(x*.03f+50,y*.03f,4)-.47f)+3*(fbm(x*.16f+90,y*.16f,3)-.44f);f lo=fbm(x*.018f+t*.03f,y*.018f+7,4);f hot=ss(.44f,.72f,lo);f a,b;vor(X/17,Y/17,3,&a,&b);f w=.035f+.13f*hot,fw=fp/17*1.2f;f e=(b-a);f c1=(1-ss(w*.25f,w+fw,e))*w/(w+fw*.6f);vor(X/5.2f+40,Y/5.2f,9,&a,&b);f w2=.02f+.11f*hot,f2=fp/5.2f*1.2f;f c2=(1-ss(w2*.2f,w2+f2,b-a))*w2/(w2+f2*.6f);
 f cr=fbm(X*.35f,Y*.35f,4);f T=mx(c1*(.72f+.35f*hot),c2*(.34f+.42f*hot))+.10f*hot+.16f*ss(.5f,.8f,cr)*hot;T=mx(T,.75f*ss(.70f,.80f,lo+(cr-.45f)*.25f));kor(T,o);f k=.012f+.02f*cr;for(int p=0;p<3;p++)o[p]+=k*(FT.hz[p]+.2f);}
void firtina(const FT_*q){FT=*q;}void akis(const f*a){memcpy(FL,a,sizeof FL);}
// kapali gok: kabarik, dalgali bulut tabani + uzaktaki yagmur perdeleri + ufuk aydinligi + simsek
static void firt(f vx,f vy,f vz,int det,f*c){f vv=mx(vz,0);f az=atan2f(vy,vx);f el=asinf(cl(vv,0,1));f q=1-expf(-vv*FT.hk);
 f da=az-FT.gaz;da-=6.28319f*floorf(da/6.28319f+.5f);f de=el-FT.gel;f gl=expf(-(da*da+de*de*2.2f)/(FT.gw*FT.gw));f db=az-FT.faz;db-=6.28319f*floorf(db/6.28319f+.5f);f dl=el-FT.fel;f fl=expf(-(db*db+dl*dl*1.6f)/(FT.fw*FT.fw));
 f zz=vv+.075f;f X=vx/zz*FT.cs+FT.t*FT.drift,Y=vy/zz*FT.cs+FT.t*FT.drift*.3f;int o=det?6:3;f w1=nz(X*.55f+3,Y*.55f+FT.t*.02f),w2=nz(X*.55f+31,Y*.55f+7);f A=X+2.0f*w1,B=Y+2.0f*w2;f n=fbm(A,B,o);f n2=fbm(A+.16f*cosf(FT.gaz),B+.16f*sinf(FT.gaz),o-1>4?4:o-1);
 f vis=ss(.0f,.16f,vv);f rel=cl((n-n2)*3.2f,-.6f,.6f);f m=1+FT.con*vis*((n-.47f)*2.4f+rel);m=mx(m,.10f);
 f cu=0;if(FT.cur>0){f sl=az+vv*.35f;cu=FT.cur*ss(.40f,.72f,fbm(sl*5+FT.t*.02f,vv*1.2f+4,det?4:2))*expf(-vv*3.4f)*(.75f+.5f*nz(sl*60,vv*2));}
 for(int p=0;p<3;p++){f b=(FT.hz[p]*(1-q)+FT.zen[p]*q)*m;b+=FT.g[p]*gl*(.30f+.70f*m*m)*(1-.5f*vis*ss(.45f,.62f,n));b+=FT.fl[p]*fl*(.25f+1.5f*cl(1-(n-.32f)*2.6f,0,1));c[p]=b*(1-cu*.62f)+cu*.10f*FT.hz[p];}}
// gok rengi. a: piksel acisi, det: ayrintili (bulut)
static void env(const K*k,f vx,f vy,f vz,f a,int det,f*c){if(FT.on>0){firt(vx,vy,vz,det,c);return;}f vv=mx(vz,.0005f);f sk[3],nk[3];lut(&TS,vx,vy,vv,k->sun[0],k->sun[1],sk);lut(&TN,vx,vy,vv,k->key[0],k->key[1],nk);
 f T[3];atm(vv,T);f v[3]={vx,vy,vv},d[3],S[3],P[3]={cosf(k->lat),0,sinf(k->lat)},rc[3],t;ef(k,v,d);ef(k,k->sun,S);f tau=0;rc[0]=rc[1]=rc[2]=0;t=0;f op=expf(-tau*1.3f);
 for(int p=0;p<3;p++)c[p]=sk[p]*k->lutI+nk[p]*k->nlut+k->night[p]*(.55f+.6f*expf(-vv*4))+rc[p]*k->ringI*T[p];
 if(k->starI>0&&STAR){f u=(atan2f(d[1],d[0])/6.28319f+.5f)*SW,w=(.5f-asinf(cl(d[2],-1,1))/3.14159f)*SHh;int i=u,j=w;i=((i%SW)+SW)%SW;j=cl(j,0,SHh-2);int i1=(i+1)%SW;u-=floorf(u);w-=floorf(w);f s=(STAR[j*SW+i]*(1-u)+STAR[j*SW+i1]*u)*(1-w)+(STAR[(j+1)*SW+i]*(1-u)+STAR[(j+1)*SW+i1]*u)*w;for(int p=0;p<3;p++)c[p]+=s*op*k->starI*T[p];}
 f mu=vx*k->sun[0]+vy*k->sun[1]+vz*k->sun[2];if(k->sr>0){f os=expf(-tau/mx(.12f,fabsf(d[2])));f an=acosf(cl(mu,-1,1));f q=ss(k->sr*1.03f,k->sr*.97f,an);if(q>0)for(int p=0;p<3;p++)c[p]+=q*(1-.5f*powf(mn(an/k->sr,1),4))*k->sunI*T[p]*(os*.99f+.01f)*(det?1:.6f);f gl=k->sg*(expf(-an/(k->sr*1.6f))*.5f+expf(-an/.16f)*.10f);for(int p=0;p<3;p++)c[p]+=gl*T[p]*(.25f+.75f*os);}
 if(k->cov>0&&vz>.004f){f zz=vz+.035f;f X=vx/zz*k->ch*k->cs+k->t*k->cwx,Y=vy/zz*k->ch*k->cs*1.6f;int o=det?7:4;f wr=nz(X*.7f+3,Y*.7f)*1.4f;f n=fbm(X+wr,Y+wr*.6f,o);f th=1-k->cov;f den=ss(th*.62f,th*.62f+.34f,n);if(den>.003f){f e=.22f;f n2=fbm(X+wr+k->sun[0]*e,Y+wr*.6f+k->sun[1]*e,o-2);f li=expf(-mx(0,(n2-th*.62f))*3.4f);f pw=.30f+1.1f*powf(mx(0,mu),6)+3.f*powf(mx(0,mu),40);f A[3];
   atm(cl(k->sun[2]+.05f,.012f,1),A);f hz=ss(.0f,.10f,vz);f al=den*.93f*hz;f kk=k->sun[2]>-.09f?1:0;f km=mx(0,vx*k->key[0]+vy*k->key[1]+vz*k->key[2]);for(int p=0;p<3;p++){f cc=A[p]*pw*li*k->sunI*.0016f*kk*(1-ss(.9f,1.f,den)*.4f)+k->amb[p]*(.5f-.22f*den)+k->keyc[p]*(1-kk)*(.05f+.12f*km*km*km)*li;c[p]=c[p]*(1-al)+al*(cc*T[p]+sk[p]*k->lutI*(1-T[p]));}}}
}
// deniz egimleri: 2 karo, mip'li
static f*WS[2][11];static f WV[2][11];static int WN;static f WL[2];
void dalga(int ti,const f*sx,const f*sy,int n,f L){WN=n;WL[ti]=L;int w=n;for(int l=0;l<11&&w>=1;l++,w/=2){if(!WS[ti][l])WS[ti][l]=malloc(8*w*w);f*o=WS[ti][l];double v=0;if(l==0)for(int i=0;i<n*n;i++){o[2*i]=sx[i];o[2*i+1]=sy[i];v+=sx[i]*sx[i]+sy[i]*sy[i];}
  else{const f*q=WS[ti][l-1];int W=w*2;for(int j=0;j<w;j++)for(int i=0;i<w;i++)for(int p=0;p<2;p++){f s=.25f*(q[2*(2*j*W+2*i)+p]+q[2*(2*j*W+2*i+1)+p]+q[2*((2*j+1)*W+2*i)+p]+q[2*((2*j+1)*W+2*i+1)+p]);o[2*(j*w+i)+p]=s;v+=s*s;}}WV[ti][l]=v/w/w;}}
static void ws(int ti,f x,f y,f lv,f*s,f*var){int l=cl(floorf(lv),0,8);f fr=cl(lv-l,0,1);for(int q=0;q<2;q++){int m=l+q;int w=WN>>m;const f*T=WS[ti][m];f X=x/WL[ti]*w-.5f,Y=y/WL[ti]*w-.5f;int i=floorf(X),j=floorf(Y);f u=X-i,v=Y-j;int a=i&(w-1),b=(i+1)&(w-1),c=(j&(w-1))*w,d=((j+1)&(w-1))*w;f g=q?fr:1-fr;for(int p=0;p<2;p++)s[p]+=g*((T[2*(c+a)+p]*(1-u)+T[2*(c+b)+p]*u)*(1-v)+(T[2*(d+a)+p]*(1-u)+T[2*(d+b)+p]*u)*v);*var+=g*(WV[ti][0]-WV[ti][m]);}}
// yagmur damlasi halkalari: egim
static void hal(f x,f y,f t,f px,f*s){for(int L=0;L<3;L++){f c=.30f+.12f*L;f fd=1-ss(.012f,.07f,px);if(fd<=0)return;int i=floorf(x/c+L*.37f),j=floorf(y/c+L*.61f);f per=.55f+.35f*hf(i,j,L+3);f q=t/per+hf(i,j,L);int k=floorf(q);q-=k;f a=(hf(i+k*7,j,L+20)*.7f+.15f-L*.37f+i)*c,b=(hf(i,j+k*5,L+40)*.7f+.15f-L*.61f+j)*c;f dx=x-a,dy=y-b,r=sqrtf(dx*dx+dy*dy)+1e-4f;f R=q*c*.55f;f w=(r-R)/.016f;if(fabsf(w)<4){f A=sinf(w*1.9f)*expf(-w*w*.35f)*(1-q)*(1-q)*.75f*fd*FT.rip;s[0]+=A*dx/r;s[1]+=A*dy/r;}}}
// ---- binalar: x,y,yarim en,yarim boy,tepe,tohum
static int bina(const f*B,int nb,f ox,f oy,f oz,f dx,f dy,f dz,f*zt,f*n){int id=-1;if(fabsf(dx)<1e-6f)dx=1e-6f;if(fabsf(dy)<1e-6f)dy=1e-6f;if(fabsf(dz)<1e-6f)dz=1e-6f;for(int b=0;b<nb;b++){const f*q=B+6*b;f x0=(q[0]-q[2]-ox)/dx,x1=(q[0]+q[2]-ox)/dx,y0=(q[1]-q[3]-oy)/dy,y1=(q[1]+q[3]-oy)/dy;f xa=mn(x0,x1),xb=mx(x0,x1),ya=mn(y0,y1),yb=mx(y0,y1);f z1=(q[4]-oz)/dz,za=-1e9,zb=1e9;if(dz>0)zb=z1;else za=z1;
  f a=mx(mx(xa,ya),za),c=mn(mn(xb,yb),zb);if(a<c&&a>1&&a<*zt){*zt=a;id=b;n[0]=n[1]=n[2]=0;if(a==xa)n[0]=dx>0?-1:1;else if(a==ya)n[1]=dy>0?-1:1;else n[2]=1;}}return id;}
static void binaren(const K*k,const f*q,const f*n,f x,f y,f h,f fw,f*c){f u=n[0]!=0?y-q[1]:x-q[0];int sd=q[5];f r1=hf(sd,3,9),r2=hf(sd,5,9),r3=hf(sd,7,9);f gw=3.2f+2.2f*r1,gh=3.9f+.8f*r2;f fx=u/gw,fy=h/gh;int ix=floorf(fx),iy=floorf(fy);f ax=fx-ix,ay=fy-iy;f e=mx(.04f,fw/gw);
 f wn=ss(.14f-e,.14f+e,ax)*(1-ss(.86f-e,.86f+e,ax))*ss(.22f-e,.22f+e,ay)*(1-ss(.84f-e,.84f+e,ay));f bl=.35f+.65f*ss(.5f,1.8f,fw/gw);wn=wn*(1-bl)+.45f*bl;f fl=hf(iy,sd,31);f on=hf(ix+700,iy+900,sd)<(.05f+.10f*r3)*(fl<.10f?2.4f:1);f br=.25f+1.3f*powf(hf(ix+100,iy+90,sd+5),2);f onb=(.05f+.10f*r3)*.62f;f L=(on*br*(1-bl)+onb*bl*.45f)*wn;if(n[2]>0)L=0;f wm=hf(ix/3+50,iy+20,sd+9);
 f lc[3]={1.f,.66f+.16f*wm,.32f+.40f*wm};f nl=mx(0,n[0]*k->key[0]+n[1]*k->key[1]+n[2]*k->key[2]);f we=fbm(u*.09f+sd*3,h*.03f+sd,5),wk=fbm(u*.9f+sd,h*.05f,4);f al=(.055f+.05f*r1)*(.35f+1.0f*we+.5f*wk)*(1-.45f*ss(7.f,0.f,h+wk*6));if(fabsf(ay-.02f)<.05f)al*=1.35f;for(int p=0;p<3;p++){c[p]=al*(k->keyc[p]*nl+k->amb[p]*1.3f)*(1-.5f*wn)+L*lc[p]*k->lit;}
 f st=(expf(-h/9.f)*.10f+expf(-h/70.f)*.030f)*k->lit;c[0]+=st;c[1]+=st*.62f;c[2]+=st*.30f;}
// ---- sis/pus
static void pus(const K*k,f z,f h,f vx,f vy,f vz,f*c){f d=z;f a=k->pz/k->exth,b=h/k->exth;f m=fabsf(b-a)<1e-3f?expf(-a):(expf(-a)-expf(-b))/(b-a);f o=k->ext*d*mn(m,4);f a2=k->pz/k->fogh,b2=mx(h,0)/k->fogh;f m2=fabsf(b2-a2)<1e-3f?expf(-a2):(expf(-a2)-expf(-b2))/(b2-a2);
 f x=k->px+vx*d*.7f,y=k->py+vy*d*.7f;f n=k->fog>0?.25f+1.5f*fbm(x*.0016f/(k->fogh/60)+k->t*.02f,y*.0016f/(k->fogh/60),4):1;f o2=k->fog*d*mn(m2,4)*n;f hc[3];K q=*k;q.cov=0;q.starI=0;q.ringI*=.0f;q.sr=0;f l=1/sqrtf(vx*vx+vy*vy+.0025f);env(&q,vx*l,vy*l,.05f*l,.01f,0,hc);f mu=mx(0,vx*k->sun[0]+vy*k->sun[1]+vz*k->sun[2]);
 for(int p=0;p<3;p++){f be=p==0?.80f:p==1?1.f:1.32f;f T=expf(-o*be-o2);f km=mx(0,vx*k->key[0]+vy*k->key[1]+vz*k->key[2]);f fc=hc[p]*.95f;(void)mu;(void)km;c[p]=c[p]*T+fc*(1-T);}}
void ciz(const K*k,const f*B,int nb,int W,int Hh,f*out,f*dep){f cy=cosf(k->yaw),sy=sinf(k->yaw);f pa=1/k->foc;
 for(int X=0;X<W;X++){f la=(X+.5f-W*.5f)/k->foc;f dx=cy+sy*la,dy=sy-cy*la;f z=.8f;int sky=k->mode==1;f zmax=k->mode==1?0:52000;
  for(int Y=Hh-1;Y>=0;Y--){f sl=(k->hor-(Y+.5f))/k->foc;f vl=sqrtf(1+la*la+sl*sl);f vx=dx/vl,vy=dy/vl,vz=sl/vl;f c[3];f zz=1e9;int hit=0; // 1 kara 2 su 3 bina
   if(!sky&&zmax>0){f h=k->pz+sl*z,g=mx(HD(k->px+dx*z,k->py+dy*z,z),k->sea);f lo=z;while(h>g){lo=z;z+=mx(.10f,mn(z*.004f+(h-g)*.25f,60));if(z>zmax||(sl>0&&h>4200)){sky=1;break;}h=k->pz+sl*z;g=mx(HD(k->px+dx*z,k->py+dy*z,z),k->sea);}
    if(!sky){if(z>lo){f a=lo,b=z;for(int q=0;q<8;q++){f m=.5f*(a+b);if(k->pz+sl*m>mx(HD(k->px+dx*m,k->py+dy*m,m),k->sea))a=m;else b=m;}z=b;}zz=z;hit=HD(k->px+dx*z,k->py+dy*z,z)<=k->sea+.02f?2:1;}}
   if(k->mode==1&&sl<0){zz=(k->sea-k->pz)/sl;hit=2;}
   f bn[3];int id=-1;if(nb){f q=hit?zz:1e9;id=bina(B,nb,k->px,k->py,k->pz,dx,dy,sl,&q,bn);if(id>=0){zz=q;hit=3;}}
   f x=k->px+dx*zz,y=k->py+dy*zz,h=k->pz+sl*zz;
   if(hit==3){binaren(k,B+6*id,bn,x,y,h,zz*pa,c);pus(k,zz*vl,h,vx,vy,vz,c);}
   else if(hit==1){f e=mx(.35f,zz*pa*.9f);f hx=HD(x+e,y,zz),hxm=HD(x-e,y,zz),hy=HD(x,y+e,zz),hym=HD(x,y-e,zz);f nx=(hxm-hx)/(2*e),ny=(hym-hy)/(2*e);f px=zz*pa;
     f slm=sqrtf(nx*nx+ny*ny);f px2=px*vl*.8f;f gX=0,gY=0,cv=0;{f am=.42f*ss(.12f,.75f,slm)+.05f;f u=x+.55f*h,v=y-.65f*h;f wl=92;for(int o=0;o<9&&wl>2.2f*px2;o++,wl*=.47f){f F=1/wl;f fd=ss(2.2f*px2,5*px2,wl);f d[2];f q=nzd(u*F+o*7.3f,v*F+o*3.1f,d);f rg=(q>.5f?-1:1)*1.f;gX+=am*fd*(d[0]*.5f+rg*d[0]*.5f);gY+=am*fd*(d[1]*.5f+rg*d[1]*.5f);cv+=fd*(fabsf(q-.5f)-.22f)*.30f;}}
     f sx=nx-gX,sy_=ny-gY;f slp=sqrtf(sx*sx+sy_*sy_);
     f n1=fbm(x*.004f,y*.004f,6),n2=fbm(x*.06f+9,y*.06f,5);f sn=mn(k->snow,1)*ss(k->snh-160,k->snh+160,h+(n1-.5f)*420)*ss(1.32f*k->snow,.86f*k->snow,slp*.55f+slm*.45f+(n2-.5f)*.5f+(n1-.45f)*.8f);nx-=gX*(1-.82f*sn);ny-=gY*(1-.82f*sn);
     f nn=1/sqrtf(1+nx*nx+ny*ny);nx*=nn;ny*=nn;f gx=x/CELL,gy=y/CELL;f sh=bil(SH,gx,gy),ao=bil(AO,gx,gy);f nl=mx(0,nx*k->key[0]+ny*k->key[1]+nn*k->key[2]);
     f str=.5f+.5f*sinf(h*.12f+n1*16);f va=.55f+.75f*n1+.45f*(n2-.5f)+.10f*(str-.5f)-cl(cv,-.35f,.35f)*.9f;va=mx(va,.25f);
     f so=(FT.dere>0?ss(1.75f,.85f,slm+(n2-.5f)*1.3f+(n1-.45f)*1.6f):ss(.55f,.28f,slm+(n2-.5f)*.3f))*(1-sn);if(FT.dere>0){f b=nz(x*.21f,y*.21f)*.6f+nz(x*.53f,y*.53f)*.4f;f fd=1-ss(1.5f,5.f,px);va*=1+so*(1.5f*(b-.5f)*fd);}
     f nv=mx(.03f,-(nx*vx+ny*vy+nn*vz));f dif=nl*(.8f+.2f/(.35f+nv+nl)*.9f);f hhx=k->key[0]-vx,hhy=k->key[1]-vy,hhz=k->key[2]-vz;f hl=1/sqrtf(hhx*hhx+hhy*hhy+hhz*hhz);f nh=mx(0,(nx*hhx+ny*hhy+nn*hhz)*hl);f sp=powf(nh,24)*.10f*(sn+k->wet*.15f)+powf(nh,120)*.06f*k->wet*n2;
     f gr=1;if(px<.05f)gr=1+(hf((int)floorf(x*40),(int)floorf(y*40),5)-.5f)*.25f*(1-ss(.012f,.05f,px))*ss(.002f,.012f,px);
     f bo=mx(0,.5f-.5f*nl)*.06f;for(int p=0;p<3;p++){f al=(k->rock[p]*(1-so)+k->soil[p]*so)*va*gr;al=al*(1-sn)+sn*(p==2?.90f:p==1?.87f:.85f)*(.93f+.12f*n2);f ek=0;if(FT.pr>0){f a=FT.pl[0]-x,b=FT.pl[1]-y,d=FT.pl[2]-h;f r2=a*a+b*b+d*d;f nl2=mx(0,(nx*a+ny*b+nn*d)/sqrtf(r2+1)*.8f+.2f);ek+=FT.pc[p]*nl2*FT.pr*FT.pr/(FT.pr*FT.pr+r2)*ao;}if(FT.lava>0)ek+=FT.lava*(p==0?1.f:p==1?.30f:.05f)*bil(DT,gx,gy)*(.5f+.5f*n2);c[p]=al*ek+al*(k->keyc[p]*(dif*sh+bo)+k->amb[p]*ao*ao*(.40f+.60f*nn)*(sn>0?1+.0f*sn:1))+k->keyc[p]*sp*sh;}
     if(FT.lava>0){f a=bil(FL,gx+(fbm(x*.03f,y*.03f,3)-.44f)*1.6f,gy+(fbm(x*.03f+40,y*.03f,3)-.44f)*1.6f);if(a>.02f){f e2=CELL*2.f;f g1=bil(HM,(x+e2)/CELL,y/CELL)-bil(HM,(x-e2)/CELL,y/CELL),g2=bil(HM,x/CELL,(y+e2)/CELL)-bil(HM,x/CELL,(y-e2)/CELL);f l=1/sqrtf(g1*g1+g2*g2+1e-6f);g1*=-l;g2*=-l;f al_=(x*g1+y*g2)*.012f-k->t*.10f,ac=(-x*g2+y*g1);f q=fbm(ac*.05f/(1+px*.05f),al_,4),q2=nz(ac*.16f,al_*5);f T=ss(.05f,.75f,a)*(.30f+1.15f*ss(.30f,.68f,q*.8f+q2*.2f));f kc[3];kor(T*(.55f+.55f*a),kc);f d=1-.85f*ss(.05f,.3f,a);for(int p=0;p<3;p++)c[p]=c[p]*d+kc[p]*FT.lava;}}
     if(FT.dere>0){f e2=CELL*1.6f;f gx2=bil(HM,(x+e2)/CELL,y/CELL)-bil(HM,(x-e2)/CELL,y/CELL),gy2=bil(HM,x/CELL,(y+e2)/CELL)-bil(HM,x/CELL,(y-e2)/CELL);f gl=1/sqrtf(gx2*gx2+gy2*gy2+1e-6f);gx2*=-gl;gy2*=-gl;f sm=2*e2/gl*0+sqrtf(1/(gl*gl))/(2*e2);
      f a=bil(FL,gx+(fbm(x*.05f,y*.05f,3)-.44f)*2.2f,gy+(fbm(x*.05f+40,y*.05f,3)-.44f)*2.2f);f w=ss(.26f,.58f,a+(n2-.5f)*.30f);if(w>0){ // akis boyunca uzayan kopuk izleri (iki evreli akis)
       f q=0;for(int P=0;P<2;P++){f ph=k->t*.8f+P*.5f+.6f*nz(x*.02f,y*.02f);f k0=floorf(ph);ph-=k0;f wt=1-fabsf(2*ph-1);f X2=x-gx2*(ph-.5f)*26+k0*13.7f+P*55,Y2=y-gy2*(ph-.5f)*26+k0*5.1f;f sl=0;for(int m=-3;m<=3;m++){f b=m*2.3f;sl+=.62f*nz((X2+gx2*b)*.62f,(Y2+gy2*b)*.62f)+.38f*nz((X2+gx2*b)*1.7f,(Y2+gy2*b)*1.7f);}q+=wt*sl/7;}
       q=ss(.40f,.60f,q);f ed=1-ss(.0f,.5f,w)*.55f;f fo=(.18f+.82f*q)*(.45f+.55f*ss(.25f,1.1f,sm));f lt=k->amb[1]*(.75f+.25f*ao)+k->keyc[1]*.35f;for(int p=0;p<3;p++){f mu=(p==0?.150f:p==1?.108f:.070f),wh=(p==0?.60f:p==1?.52f:.39f);f v=(mu*(1-fo)+wh*fo)*lt*1.25f*(.55f+.45f*(1-ed)+.0f);f al=cl(w*1.6f,0,1);c[p]=c[p]*(1-al)+v*al;}}}
     pus(k,zz*vl,h,vx,vy,vz,c);}
   else if(hit==2&&FT.golet>0){lavf(x,y,k->t,mx(zz*pa,.35f*zz*pa/mx(.03f,-vz)),c);f D=zz*vl;pus(k,D,0,vx,vy,vz,c);}
   else if(hit==2){f D=zz*vl;f fp=D*pa;f gz=mx(.004f,-vz);c[0]=c[1]=c[2]=0;const int NS=6;for(int q=0;q<NS;q++){f o=((q+hf(X,Y*7+q,11))/NS-.5f)*fp/gz;f sx=x+vx/mx(.05f,sqrtf(vx*vx+vy*vy))*o,sy=y+vy/mx(.05f,sqrtf(vx*vx+vy*vy))*o;f s[2]={0,0},var=0;f lv0=log2f(mx(fp*1.6f+fabsf(fp/gz)/NS*.5f,1e-3f)/(WL[0]/WN)),lv1=log2f(mx(fp*1.6f+fabsf(fp/gz)/NS*.5f,1e-3f)/(WL[1]/WN));ws(0,sx,sy,lv0,s,&var);ws(1,sx+31,sy+17,lv1,s,&var);
      if(FT.rip>0){hal(sx,sy,k->t,fp,s);}f u1=hf(X*3+q,Y,(int)(k->t*30)+5),u2=hf(X,Y*3+q,(int)(k->t*30)+6);f rg=sqrtf(-1.f*logf(mx(u1,1e-5f))*var*.55f);f gx=s[0]+rg*cosf(6.283f*u2),gy=s[1]+rg*sinf(6.283f*u2);f nn=1/sqrtf(1+gx*gx+gy*gy),nx=-gx*nn,ny=-gy*nn;f cs=-(vx*nx+vy*ny+vz*nn);if(cs<.02f)cs=.02f;f rx=vx+2*cs*nx,ry=vy+2*cs*ny,rz=vz+2*cs*nn;if(rz<.002f)rz=mx(.002f,-rz*.4f);
      f fr=.02f+.98f*powf(1-mn(1,cs+sqrtf(var)*.25f),5);f ec[3];int bi=-1;f bn2[3],bq=1e9;if(nb&&ry<0)bi=bina(B,nb,sx,sy,k->sea,rx,ry,rz,&bq,bn2);if(bi>=0){binaren(k,B+6*bi,bn2,sx+rx*bq,sy+ry*bq,k->sea+rz*bq,2.5f,ec);pus(k,bq,rz*bq,rx,ry,rz,ec);}else env(k,rx,ry,rz,.004f+sqrtf(var)*.12f,0,ec);
      f fo=k->wet*ss(.20f,.42f,sqrtf(s[0]*s[0]+s[1]*s[1])*.8f+(fbm(sx*.25f,sy*.25f,4)-.5f)*.35f);for(int p=0;p<3;p++){f dp=FT.mud[p]*(k->amb[p]*1.2f+k->keyc[p]*.25f*mx(.1f,k->key[2]));f v=ec[p]*fr+dp*(1-fr);v=v*(1-fo)+fo*.6f*(k->amb[p]*.8f+k->keyc[p]*.35f);c[p]+=v/NS;}}
     pus(k,D,0,vx,vy,vz,c);}
   else{env(k,vx,vy,vz,pa,1,c);if(k->fog>0||1){f vv=mx(vz,.004f);f o=k->fog*k->fogh/vv*expf(-k->pz/k->fogh)*.6f;f T=expf(-mn(o,6));if(T<.99f){K q=*k;q.cov=0;q.starI=0;q.ringI=0;q.sr=0;f hc[3];f l=1/sqrtf(vx*vx+vy*vy+.0025f);env(&q,vx*l,vy*l,.05f*l,.01f,0,hc);for(int p=0;p<3;p++)c[p]=c[p]*T+(hc[p]*.9f+k->amb[p]*.1f+k->keyc[p]*.02f)*(1-T);}}}
   f*o=out+3*(Y*W+X);o[0]=c[0];o[1]=c[1];o[2]=c[2];dep[Y*W+X]=hit?zz:1e9;}}}
// ---- uzay: Dunya + halka + kayalar. A: [renk*3,bulut,su,gece] 4096x2048 float
static const f*ET;static const f*MT;static int MW,MH;void doku(const f*e,const f*m,int w,int h){ET=e;MT=m;MW=w;MH=h;}
static void et(f u,f v,f*o){u=(u-floorf(u))*4096;v=cl(v*2048-.5f,0,2046.9f);int i=u,j=v;u-=i;v-=j;int a=i&4095,b=(i+1)&4095;const f*p=ET+6*(j*4096+a),*q=ET+6*(j*4096+b),*r=ET+6*((j+1)*4096+a),*s=ET+6*((j+1)*4096+b);for(int c=0;c<6;c++)o[c]=(p[c]*(1-u)+q[c]*u)*(1-v)+(r[c]*(1-u)+s[c]*u)*v;}
void uzay(const f*P,const f*Rg,const f*Up,const f*Fw,const f*S,f foc,f lon,int W,int Hh,f sI,f rI,f*out){
 for(int Y=0;Y<Hh;Y++)for(int X=0;X<W;X++){f a=(X+.5f-W*.5f)/foc,b=(Hh*.5f-Y-.5f)/foc;f d[3];f l=1/sqrtf(1+a*a+b*b);for(int p=0;p<3;p++)d[p]=(Fw[p]+a*Rg[p]+b*Up[p])*l;f c[3]={0,0,0};
  if(STAR){f u=(atan2f(d[1],d[0])/6.28319f+.5f)*SW,w=(.5f-asinf(cl(d[2],-1,1))/3.14159f)*SHh;int i=u,j=w;i=((i%SW)+SW)%SW;j=cl(j,0,SHh-2);int i1=(i+1)%SW;u-=floorf(u);w-=floorf(w);f s=(STAR[j*SW+i]*(1-u)+STAR[j*SW+i1]*u)*(1-w)+(STAR[(j+1)*SW+i]*(1-u)+STAR[(j+1)*SW+i1]*u)*w;c[0]=c[1]=c[2]=s*sI;}
  f B=P[0]*d[0]+P[1]*d[1]+P[2]*d[2],C=P[0]*P[0]+P[1]*P[1]+P[2]*P[2];f D=B*B-C+1;f te=1e9;f cr=sqrtf(mx(0,C-B*B));
  f fo=1/foc*sqrtf(C);if(B<0){f ins=cl((1-cr)/fo+.5f,0,1);if(ins>0){f t=-B-sqrtf(mx(D,0));te=t;f n[3]={P[0]+d[0]*t,P[1]+d[1]*t,P[2]+d[2]*t};f nl=n[0]*S[0]+n[1]*S[1]+n[2]*S[2];f A[6],A2[6];f u=atan2f(n[1],n[0])/6.28319f+lon,v=.5f-asinf(cl(n[2],-1,1))/3.14159f;et(u,v,A);et(u-S[1]*.0014f,v+S[2]*.0016f,A2);f ca=powf(cl(A[3]*1.15f-.04f,0,1),1.15f);
     f rs=1;if(n[2]*S[2]<0){f q=-n[2]/S[2];f x=n[0]+S[0]*q,y=n[1]+S[1]*q;f r=sqrtf(x*x+y*y);if(0){f kk=RN/(R1_-R0_);f ta=(pre(RT,(r+.004f-R0_)*kk)-pre(RT,(r-.004f-R0_)*kk))/(.008f*kk);rs=expf(-ta*1.1f)*.93f+.07f;}}
     f mv=mx(.02f,-(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]));f df=mx(0,nl)*rs;f hx[3];f hl=0;for(int p=0;p<3;p++){hx[p]=S[p]-d[p];hl+=hx[p]*hx[p];}hl=1/sqrtf(hl);f nh=mx(0,(n[0]*hx[0]+n[1]*hx[1]+n[2]*hx[2])*hl);f sp=(powf(nh,300)*1.2f+powf(nh,50)*.16f)*A[4]*(1-ca)*rs*(nl>0);
     f hz=powf(1-mv,2.8f)+.05f;for(int p=0;p<3;p++){f al=A[p]*1.25f+(p==2?.016f:p==1?.006f:.0015f)*A[4];f sc=p==0?.92f:p==1?.70f+.26f*cl(nl*4,0,1):.55f+.45f*cl(nl*3,0,1);f cs=(1-.40f*cl(A2[3]-A[3]*.3f,0,1));f e=(al*df*cs*(1-ca)+ca*(.16f+.80f*A[4])*mx(0,nl)*rs*(.74f+.3f*cl(1-(A2[3]-A[3])*1.7f,0,1.5f)))*sc*2+sp*(p==0?1:p==1?.86f:.66f);f ac=p==0?.17f:p==1?.40f:.95f;e=e*(1-.55f*hz)+hz*ac*cl(nl*1.5f+.12f,0,1)*(.35f+.65f*rs);
       e+=A[5]*(1-ca*.7f)*(1-ss(-.08f,.08f,nl))*EC[p]*1.2f;c[p]=c[p]*(1-ins)+e*ins;}}
    if(ins<1){f al=mx(0,cr-1);f t=-B;f q[3]={P[0]+d[0]*t,P[1]+d[1]*t,P[2]+d[2]*t};f Lr=cl((q[0]*S[0]+q[1]*S[1]+q[2]*S[2])/cr*1.6f+.35f,0,1);f g=(expf(-al/.011f)*.95f+expf(-al/.035f)*.14f)*(1-ins)*Lr;c[0]+=g*.2f;c[1]+=g*.46f;c[2]+=g;}}
  f rc[3]={0,0,0},t=0;f tau=0;if(0){f n=ss(.0f,.05f,t);f op=1-expf(-tau*mn(4,.35f/mx(.02f,fabsf(d[2]))));for(int p=0;p<3;p++)c[p]=c[p]*(1-op*n)+rc[p]*rI*n;}
  f*o=out+3*(Y*W+X);for(int p=0;p<3;p++)o[p]=c[p];}}
// ---- hacimsel firtina hucresi: donen, katmanli dev bulut. km; kamera (0,0,0), ileri +z. cikti rgba (on carpimli)
typedef struct{f t,foc,hor,dist,cx,base;f sun[3],sc[3],am[3],un[3],fl[3],fp[3];}HC;
static f hden(const HC*k,f x,f y,f z,int o){f dx=x-k->cx,dz=z-k->dist;f r=sqrtf(dx*dx+dz*dz);f b=k->base;if(y<b*.35f||r>13)return 0;f a=atan2f(dz,dx);f Rr=2.7f+2.6f*ss(b,b+3.f,y)+3.5f*ss(b+3.2f,b+6.f,y);
 f sw=a+k->t*.035f+1.5f*logf(r+.6f)-.25f*(y-b);f ca=cosf(sw),sa=sinf(sw);f lay=.55f*sinf((y+.10f*sinf(sw*2+1)+.12f*r)*8.5f)+.26f*sinf((y+.05f*r)*19+sw);
 f n=f3(ca*(1.6f+r*.75f)+20,sa*(1.6f+r*.75f)+20,y*2.6f+30,o);f e=(Rr+lay*(1-ss(b+3.5f,b+5,y))*1.1f-r)*1.25f; // yan kenar
 f bt=y-(b+.16f*r*(r>2.2f)-.35f*(r>2.2f)+.30f*(n-.45f)+.17f*sinf(r*5.5f-sw*1.0f)); // taban, spiral oluklar
 f wall=(1.05f+.35f*n-r)*1.6f;f wy=y-(b-.42f-.10f*r);f d=mn(e,bt*3.2f);d=mx(d,mn(wall,wy*3.f));return cl((d+(n-.47f)*2.9f)*2.6f,0,6);}
void hucre(const HC*k,int W,int Hh,f*out){for(int Y=0;Y<Hh;Y++)for(int X=0;X<W;X++){f*o=out+4*(Y*W+X);o[0]=o[1]=o[2]=o[3]=0;f a=(X+.5f-W*.5f)/k->foc,b=(k->hor-Y-.5f)/k->foc;if(b<.005f)continue;f l=1/sqrtf(1+a*a+b*b);f T=1,c[3]={0,0,0};f t0=k->base*.35f/b,t1=mn((k->base+8.f)/b,k->dist+11.f);t0=mx(t0,.8f);if(t0>t1)continue;f jt=hf(X,Y,3);f z=t0+jt*.10f;f mu=(a*k->sun[0]+b*k->sun[1]+k->sun[2])*l;f ph=.55f+1.6f*powf(mx(0,mu),6);
  for(int s=0;s<150&&z<t1&&T>.02f;s++){f st=.07f+z*.006f;f x=a*z,y=b*z;f d=hden(k,x,y,z,4);if(d>.01f){f q=0;f e=.16f;for(int m=0;m<4;m++){q+=hden(k,x+k->sun[0]*e,y+k->sun[1]*e,z+k->sun[2]*e,2)*e*.7f;e*=1.9f;}f li=expf(-q*1.15f)*.8f+expf(-q*.22f)*.2f;f al=1-expf(-d*st*2.3f);f up=cl((y-k->base)/4.5f,0,1);f fx=x-k->fp[0],fy=y-k->fp[1],fz=z-k->fp[2];f fg=1/(.5f+fx*fx+fy*fy+fz*fz);f lo=expf(-mx(0,y-k->base)*1.7f);
    for(int p=0;p<3;p++)c[p]+=T*al*(k->sc[p]*li*ph+k->am[p]*(.35f+.65f*up)*(1.25f-.10f*d)+k->un[p]*lo*(1.1f-.12f*d)+k->fl[p]*fg);T*=1-al;}z+=st;}
  f hz=expf(-(k->dist)*.0f);(void)hz;o[0]=c[0];o[1]=c[1];o[2]=c[2];o[3]=1-T;}}
// ---- canlilar: yuvarlak konilerin yumusak birlesimi. Q: ax ay az ra bx by bz rb (dunya)
static inline f kon(const f*q,f x,f y,f z){f bx=q[4]-q[0],by=q[5]-q[1],bz=q[6]-q[2],X=x-q[0],Y=y-q[1],Z=z-q[2];f h=cl((X*bx+Y*by+Z*bz)/(bx*bx+by*by+bz*bz+1e-8f),0,1);X-=bx*h;Y-=by*h;Z-=bz*h;return sqrtf(X*X+Y*Y+Z*Z)-(q[3]+(q[7]-q[3])*h);}
static f can(const f*Q,int n,f x,f y,f z,f kk,f sc,int det){f d=1e9;for(int i=0;i<n;i++){f e=kon(Q+8*i,x,y,z);f h=mx(kk-fabsf(d-e),0)/kk;d=mn(d,e)-h*h*kk*.25f;}
 if(det&&d<sc*.08f){f i=1/sc;d+=sc*.030f*(f3(x*i*5+40,y*i*5+40,z*i*5+40,4)-.47f);f u=f3(x*i*26+40,y*i*26+40,z*i*26+40,2)-.37f;d+=sc*.0045f*u;}return d;}
void canli(const K*k,const f*Q,int n,f kk,f sc,const f*alb,f sig,int W,int Hh,f*im,f*dep){f cy=cosf(k->yaw),sy=sinf(k->yaw);f x0=1e9,x1=-1e9,y0=1e9,y1=-1e9,zmin=1e9,zmax=0;
 for(int i=0;i<2*n;i++){const f*q=Q+4*i;f a=q[0]-k->px,b=q[1]-k->py;f F=a*cy+b*sy,r=a*sy-b*cy;if(F<.5f)return;f R=q[3]*1.3f*k->foc/F+2;f X=W*.5f+k->foc*r/F,Y=k->hor-k->foc*(q[2]-k->pz)/F;x0=mn(x0,X-R);x1=mx(x1,X+R);y0=mn(y0,Y-R);y1=mx(y1,Y+R);zmin=mn(zmin,F-q[3]*1.5f);zmax=mx(zmax,F+q[3]*1.5f);}
 for(int Y=mx(0,y0);Y<=mn(Hh-1,y1);Y++)for(int X=mx(0,x0);X<=mn(W-1,x1);X++){f la=(X+.5f-W*.5f)/k->foc,sl=(k->hor-Y-.5f)/k->foc;f dx=cy+sy*la,dy=sy-cy*la;f vl=sqrtf(1+la*la+sl*sl);f vx=dx/vl,vy=dy/vl,vz=sl/vl;f t=mx(.3f,zmin*.98f)*vl,te=mn(zmax*1.02f,dep[Y*W+X])*vl;int hit=0;f md=1e9;
  for(int i=0;i<90&&t<te;i++){f d=can(Q,n,k->px+vx*t,k->py+vy*t,k->pz+vz*t,kk,sc,1);f e=d/(t/k->foc);if(e<md)md=e;if(d<t/k->foc*.35f){hit=1;break;}t+=d*.85f;}
  if(!hit)continue;f x=k->px+vx*t,y=k->py+vy*t,h=k->pz+vz*t;f e=mx(t/k->foc*.8f,sc*.002f);f d0=can(Q,n,x,y,h,kk,sc,1);f nx=can(Q,n,x+e,y,h,kk,sc,1)-d0,ny=can(Q,n,x,y+e,h,kk,sc,1)-d0,nn=can(Q,n,x,y,h+e,kk,sc,1)-d0;f l=1/sqrtf(nx*nx+ny*ny+nn*nn+1e-14f);nx*=l;ny*=l;nn*=l;
  f nl=mx(0,nx*k->key[0]+ny*k->key[1]+nn*k->key[2]),sh=1;if(nl>0){f u=sc*.06f;for(int i=0;i<14;i++){f d=can(Q,n,x+nx*sc*.02f+k->key[0]*u,y+ny*sc*.02f+k->key[1]*u,h+nn*sc*.02f+k->key[2]*u,kk,sc,0);sh=mn(sh,cl(d/(u*.15f)+.1f,0,1));if(sh<.03f)break;u+=mx(sc*.05f,d);}}
  f ao=cl(can(Q,n,x+nx*sc*.35f,y+ny*sc*.35f,h+nn*sc*.35f,kk,sc,0)/(sc*.35f),.1f,1);f i=1/sc;f m=f3(x*i*2+40,y*i*2+40,h*i*2+40,4)*.9f+.6f*nn*0;f va=.45f+1.15f*m;f nv=mx(.0f,-(nx*vx+ny*vy+nn*vz));f fr=powf(1-nv,4);f sk[3];f rz=vz+2*nv*nn;env(k,vx+2*nv*nx,vy+2*nv*ny,mx(rz,.02f),.1f,0,sk);
  f hx=k->key[0]-vx,hy=k->key[1]-vy,hz=k->key[2]-vz;f hl=1/sqrtf(hx*hx+hy*hy+hz*hz);f nh=mx(0,(nx*hx+ny*hy+nn*hz)*hl);f sp=powf(nh,60)*.5f*sig;f*o=im+3*(Y*W+X);f c[3];
  for(int p=0;p<3;p++)c[p]=alb[p]*va*(k->keyc[p]*(nl*sh)+k->amb[p]*ao*(.62f+.38f*nn))+sig*sk[p]*(.03f+.55f*fr)*ao*(rz>0?1:.35f)+k->keyc[p]*sp*sh;
  if(FT.golet>0){f ug=(.5f-.5f*nn)*(.45f+.55f*ao)*expf(-mx(h,0)/(sc*3.6f));f v1=f3(x*i*2.3f+40,y*i*2.3f+40,h*i*2.3f+40,4),v2=f3(x*i*1.1f+70,y*i*1.1f+40,h*i*1.1f+40,3);f cr=(1-ss(.0f,.020f,fabsf(v1-.47f)))*ss(.40f,.56f,v2);f kc[3];kor(cr*(.55f+.25f*sinf(k->t*1.7f+h*.05f)),kc);for(int p=0;p<3;p++)c[p]+=alb[p]*va*FT.pc[p]*ug+kc[p]*.55f;}
  pus(k,t,mx(h,0),vx,vy,vz,c);f cv=1;(void)cv;o[0]=c[0];o[1]=c[1];o[2]=c[2];dep[Y*W+X]=t/vl;}}

// ---- hacimsel kul sutunu (km; kamera orijinde, ileri +z). Karnabahar kabartilari: 3B hucresel gurultu
#define VN 128
static f*VT;static f wor(f x,f y,f z,int n,int s){int i=floorf(x),j=floorf(y),k=floorf(z);f m=9;for(int c=-1;c<2;c++)for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int I=(i+a+n)%n,J=(j+b+n)%n,Q=(k+c+n)%n;int h=I+J*57+Q*3251;f u=i+a+hf(h,1,s)-x,v=j+b+hf(h,2,s)-y,w=k+c+hf(h,3,s)-z;f d=u*u+v*v+w*w;if(d<m)m=d;}return 1-mn(1,sqrtf(m));}
void hacim(){VT=malloc(4*VN*VN*VN);for(int k=0;k<VN;k++)for(int j=0;j<VN;j++)for(int i=0;i<VN;i++){f x=i/(f)VN,y=j/(f)VN,z=k/(f)VN;VT[(k*VN+j)*VN+i]=.60f*wor(x*4,y*4,z*4,4,1)+.27f*wor(x*9,y*9,z*9,9,2)+.13f*wor(x*20,y*20,z*20,20,3);}}
static inline f v3(f x,f y,f z){x*=VN;y*=VN;z*=VN;int i=floorf(x),j=floorf(y),k=floorf(z);f u=x-i,v=y-j,w=z-k;const int m=VN-1;int i0=i&m,i1=(i+1)&m,j0=(j&m)*VN,j1=((j+1)&m)*VN,k0=(k&m)*VN*VN,k1=((k+1)&m)*VN*VN;
 f a=VT[k0+j0+i0]*(1-u)+VT[k0+j0+i1]*u,b=VT[k0+j1+i0]*(1-u)+VT[k0+j1+i1]*u,c=VT[k1+j0+i0]*(1-u)+VT[k1+j0+i1]*u,d=VT[k1+j1+i0]*(1-u)+VT[k1+j1+i1]*u;a+=(b-a)*v;c+=(d-c)*v;return a+(c-a)*w;}
typedef struct{f t,foc,hor,cx,by,dist,r0,k,top,um,wx,v,L,gain,dens,hg;f sun[3],sc[3],am[3],un[3],fl[3],fp[3];}PL;
static f pden(const PL*k,f x,f y,f z,int o){f h=y-k->by;if(h<0||h>k->top*1.25f)return 0;f hh=h/k->top;f cx=k->cx+k->wx*powf(h,1.35f)+.10f*k->r0*sinf(h*2.1f/k->r0*.3f);f dx=x-cx,dz=z-k->dist;f r=sqrtf(dx*dx+dz*dz);f R=k->r0+k->k*powf(h,.88f)+k->um*ss(.62f,1.02f,hh)*k->top;R*=1-ss(1.0f,1.22f,hh)*.9f;if(r>R*1.75f)return 0;
 f s=1/k->L;f yy=(y-k->t*k->v*(1.05f-.05f*mn(r/R,1.4f)))*s;f a=.30f*k->t*k->v*s*.0f;(void)a;f n=v3(dx*s,yy,dz*s+.37f);if(o>1)n=n*.70f+.30f*v3(dx*s*2.6f+.3f,yy*2.6f,dz*s*2.6f);if(o>2)n=n*.90f+.10f*v3(dx*s*6.8f,yy*6.8f+.2f,dz*s*6.8f);
 return cl((1.02f-r/R+(n-.50f)*1.5f)*k->gain*mn(1,.4f+R),0,6)*ss(0,k->r0*.25f,h)*(k->um<=0?1-ss(.25f,1.05f,hh+(n-.5f)*.5f):1);}
void duman(const PL*k,int W,int Hh,f*out){for(int Y=0;Y<Hh;Y++)for(int X=0;X<W;X++){f*o=out+4*(Y*W+X);o[0]=o[1]=o[2]=o[3]=0;f a=(X+.5f-W*.5f)/k->foc,b=(k->hor-Y-.5f)/k->foc;f Rm=(k->r0+k->k*powf(k->top,.88f)+k->um*k->top)*1.7f;f z0=mx(.2f,k->dist-Rm),z1=k->dist+Rm;f T=1,c[3]={0,0,0};f jt=hf(X,Y,(int)(k->t*30)+3);f L_=k->L;f st=L_*.036f;f l=sqrtf(1+a*a+b*b);f z=z0+jt*st;f vx=a/l,vy=b/l,vz=1/l;f mu=vx*k->sun[0]+vy*k->sun[1]+vz*k->sun[2];f ph=.75f+.9f*powf(mx(0,mu),4);int em=0;
 while(z<z1&&T>.02f){f x=a*z,y=b*z;f d=pden(k,x,y,z,3);if(d<=.005f){z+=st*(em>2?2.6f:1.f);em++;continue;}em=0;
  f q=0,e=L_*.05f;for(int m=0;m<5;m++){q+=pden(k,x+k->sun[0]*e,y+k->sun[1]*e,z+k->sun[2]*e,2)*e*.65f;e*=1.8f;}q/=L_;f li=expf(-q*k->dens*1.6f)*.82f+expf(-q*k->dens*.35f)*.18f;
  f u[3]={k->cx-x,k->by-y,k->dist-z};f ul=sqrtf(u[0]*u[0]+u[1]*u[1]+u[2]*u[2])+1e-4f;f q2=0;e=L_*.07f;for(int m=0;m<2;m++){q2+=pden(k,x-0*e,y-e,z-.45f*e,1)*e;e*=2.2f;}q2/=L_;f ug=expf(-q2*k->dens*.9f)*expf(-(y-k->by)/k->hg);
  f fg=0;if(k->fl[0]>0){f fx=x-k->fp[0],fy=y-k->fp[1],fz=z-k->fp[2];f r2=(fx*fx+fy*fy+fz*fz)/(L_*L_);fg=1/(.02f+r2*3.2f)*.22f;f dn=pden(k,x-fx*.25f,y-fy*.25f,z-fz*.25f,1);fg*=expf(-dn*.55f);}
  f ao=expf(-d*.30f);f al=1-expf(-d*st/L_*k->dens*3.4f);for(int p=0;p<3;p++)c[p]+=T*al*(k->sc[p]*li*ph+k->am[p]*(.35f+.65f*ao)*(.7f+.5f*mn(1,(y-k->by)/k->top))+k->un[p]*ug+k->fl[p]*fg);T*=1-al;z+=st;}
 o[0]=c[0];o[1]=c[1];o[2]=c[2];o[3]=1-T;}}
