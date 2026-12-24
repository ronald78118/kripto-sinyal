// Kuma gomulu dev tas heykeller (ozgun tasarim; Mezopotamya sanati genel ozellikleri: boynuzlu tac, orgu sakal, kat kat etek, kanat). SDF isin yurutme.
#include "col.c"
typedef struct{f x,y,z;}v;static inline v V(f x,f y,f z){v a={x,y,z};return a;}
static inline f ln(f x,f y,f z){return sqrtf(x*x+y*y+z*z);}
static inline f smn(f a,f b,f k){f h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
static inline f ell(f x,f y,f z,f a,f b,f c){f k0=ln(x/a,y/b,z/c),k1=ln(x/a/a,y/b/b,z/c/c);return k0*(k0-1)/fmaxf(k1,1e-4f);}
static inline f rbx(f x,f y,f z,f a,f b,f c,f r){f X=fabsf(x)-a+r,Y=fabsf(y)-b+r,Z=fabsf(z)-c+r;return ln(fmaxf(X,0),fmaxf(Y,0),fmaxf(Z,0))+fminf(fmaxf(X,fmaxf(Y,Z)),0)-r;}
static inline f cap(f x,f y,f z,v a,v b,f r0,f r1){f bx=b.x-a.x,by=b.y-a.y,bz=b.z-a.z;f t=cl(((x-a.x)*bx+(y-a.y)*by+(z-a.z)*bz)/(bx*bx+by*by+bz*bz),0,1);return ln(x-a.x-t*bx,y-a.y-t*by,z-a.z-t*bz)-(r0+(r1-r0)*t);}
static inline f tri(f x){x-=floorf(x);return fabsf(2*x-1);}
// boy=1, y yukari, z on. Ayrinti (oyma) icin det=1
static f stat(f x,f y,f z,int det){
 f ax=fabsf(x);f w=.155f+.05f*ss(.6f,.0f,y);
 // govde ve kat kat etek
 f gy=y*17;f tier=(gy-floorf(gy));f d=ell(x,0,z,w,1,w*.72f);{f k=ln(x/w,0,z/(w*.72f));d=(k-1)*w*.72f*.8f;}
 if(det)d-=.007f*(1-tier)*ss(.60f,.52f,y)-.0022f*tri(atan2f(x,z)*13+floorf(gy)*.5f)*ss(.60f,.52f,y);
 d=fmaxf(d,y-.60f);
 d=smn(d,ell(ax,y-.625f,z+.005f,.205f,.075f,.105f),.06f);
 // kollar gogusta kavusur
 f ar=cap(ax,y,z,V(.185f,.635f,0),V(.205f,.475f,.045f),.046f,.040f);ar=smn(ar,cap(ax,y,z,V(.205f,.475f,.045f),V(.035f,.515f,.150f),.040f,.028f),.02f);
 if(det&&y<.60f)ar-=.0022f*tri(y*70)*ss(.1f,.16f,ax);
 d=smn(d,ar,.018f);f hd=ell(ax-.018f,y-.522f,z-.158f,.045f,.026f,.026f);if(det)hd+=.003f*ss(.3f,.0f,tri(y*48));d=smn(d,hd,.01f);
 // boyun, bas
 d=smn(d,cap(x,y,z,V(0,.66f,-.005f),V(0,.76f,.0f),.060f,.055f),.03f);
 f h=ell(x,y-.810f,z-.010f,.074f,.098f,.082f);
 h=smn(h,ell(ax-.040f,y-.795f,z-.055f,.032f,.026f,.030f),.03f);        // elmacik
 h=smn(h,rbx(ax-.030f,y-.842f-.004f*0,z-.084f,.030f,.0065f,.012f,.005f),.030f); // kas
 f nz1=cap(x,y,z,V(0,.838f,.086f),V(0,.797f,.112f),.0085f,.0125f);nz1=smn(nz1,ell(ax-.011f,y-.795f,z-.098f,.010f,.009f,.012f),.008f);h=smn(h,nz1,.010f);
 f so=ell(ax-.031f,y-.826f,z-.094f,.020f,.0115f,.016f);h=-smn(-h,so,.008f);
 f ey=ell(ax-.030f,y-.826f,z-.071f,.0165f,.0098f,.0165f);h=fminf(h,ey);if(det){f li=fabsf(ln((ax-.030f)*1,(y-.826f)*1.65f,0)-.0165f);if(z>.05f)h-=.0022f*ss(.004f,.0f,li);}
 h=smn(h,ell(x,y-.767f,z-.086f,.021f,.0055f,.014f),.005f);h=smn(h,ell(x,y-.757f,z-.085f,.018f,.0060f,.013f),.005f);
 f er=ell(ax-.078f,y-.815f,z+.004f,.012f,.028f,.018f);h=smn(h,er,.008f);
 d=smn(d,h,.015f);
 // sakal: orgu bukleler
 f bw=.060f-.010f*ss(.70f,.56f,y);f b=rbx(x,y-.655f,z-.088f-.05f*(.76f-y),bw,.095f,.030f,.022f);b=smn(b,ell(ax-.045f,y-.765f,z-.050f,.026f,.040f,.040f),.02f);
 if(det){f row=y*62;f cu=ln((tri(x*46+.25f)-.5f)*1.f,(row-floorf(row)-.5f)*1.f,0);b-=.0045f*(1-ss(.1f,.62f,cu))-.0015f;}
 d=smn(d,b,.008f);
 // sac yigini
 f s=ell(ax-.090f,y-.715f,z+.020f,.036f,.075f,.050f);if(det)s-=.003f*tri(y*48+x*8)+.0015f*tri(ax*70);d=smn(d,s,.012f);
 // boynuzlu tac
 f ty=y-.925f;f tr=.080f-.17f*ty*(ty>0?ty*3.2f:.1f);f tq=ln(x,0,z+.002f)-tr;f ta=fmaxf(tq*.95f,fabsf(ty)-.066f)-.006f;if(det)ta-=.0015f*tri(atan2f(x,z)*7);
 ta=smn(ta,ell(x,y-.995f,z+.002f,.050f,.030f,.050f),.02f);
 for(int i=0;i<3;i++){f yy=.888f+.030f*i;f rr=.088f-.004f*i;f an=atan2f(ax,z);f up=yy+.030f*powf(cl(1-an/1.9f,0,1),2.2f)-.004f;f q=ln(ln(x,0,z)-rr,y-up,0)-(.0085f-.004f*cl(1-an/.5f,0,1));ta=smn(ta,q*.85f,.004f);}
 d=smn(d,ta,.006f);
 // kanatlar (arkada, ince levha)
 {for(int w2=0;w2<2;w2++){f X=ax-.10f,Y=y-.58f;f lo=w2?-1.15f:.42f,hi=w2?-.62f:1.22f,R0=w2?.46f:.60f;f rr=ln(X,Y,0),an=atan2f(Y,X);an-=(w2?-.35f:.38f)*(rr-.15f);f u=(an-lo)/(hi-lo);f kn=w2?5.f:8.f;f R=R0*(.72f+.28f*(w2?1-u:cl(u*1.25f,0,1)))+.030f*tri(u*kn);
  f q=fmaxf(rr-R,fmaxf(-(an-lo),an-hi)*rr);f th=.021f-.012f*ss(.1f,.5f,rr);f zz=fabsf(z+.075f+.12f*X+.02f*w2)-th;f wg=fmaxf(q,zz);
  if(det&&rr>.08f){wg-=.0055f*ss(.0f,.30f,tri(u*kn))*ss(.20f,.24f,rr)-.004f;if(rr<.22f){f a1=rr*48;wg-=.0035f*(1-ss(.2f,.6f,ln(tri(u*kn*1.5f)-.5f,a1-floorf(a1)-.5f,0)));}wg+=.004f*ss(.012f,.0f,fabsf(rr-.225f))+.003f*ss(.010f,.0f,fabsf(rr-.38f));}
  d=smn(d,wg*.75f,.012f);}}
 return d;}
typedef struct{f x,y,z,yaw,tilt,h,seed,hx;}HK; // z: taban yuksekligi, hx: tahribat
static f sdw(const HK*q,f X,f Y,f Z,int det){f a=X-q->x,b=Y-q->y,c=Z-q->z;f cs=cosf(q->yaw),sn=sinf(q->yaw);f zf=a*cs+b*sn,xl=-a*sn+b*cs;f ct=cosf(q->tilt),st=sinf(q->tilt);f x2=xl*ct-c*st,y2=xl*st+c*ct;f ih=1/q->h;f x=x2*ih,y=y2*ih,z=zf*ih;
 f bb=rbx(x,y-.56f,z,.62f,.64f,.28f,.02f);if(bb>.06f)return bb*q->h;
 f d=stat(x,y,z,det);
 f n=n3(x*5+q->seed,y*5,z*5+3);f n2=n3(x*17+q->seed,y*17+5,z*17);d+=.010f*q->hx*ss(.45f,.85f,n)+.0035f*q->hx*(n2-.4f);if(d<.05f){f n9=n3(x*9.3f+q->seed*3,y*9.3f,z*9.3f);d+=.016f*q->hx*ss(.70f,.86f,n9);}
 if(det){f cr=fabsf(n3(x*4.3f+q->seed*2,y*4.3f+9,z*4.3f)-.5f);d+=.006f*q->hx*ss(.022f,.0f,cr);d+=.0016f*(n3(x*60,y*60,z*60)-.5f)+.0012f*(n3(x*150,y*150,z*150)-.5f);}
 if(q->hx>1.1f&&x>.09f&&y>.62f){f br=nz(y*7+q->seed,.5f)*.62f+nz(y*23+q->seed,2.5f)*.16f;d=fmaxf(d,fmaxf(x-.27f-.45f*(br-.4f),(x+.55f*y-.76f-.25f*(br-.4f)))*.6f);} // kirik kanat
 if(x<-.09f&&y>.8f)d=fmaxf(d,(y-1.03f-.05f*nz(x*22,q->seed))*.6f);
 return d*q->h;}
void heykel(const K*k,const HK*S,int ns,int W,int Hh,f*im,f*dep){f cy=cosf(k->yaw),sy=sinf(k->yaw);
 for(int Y=0;Y<Hh;Y++)for(int X=0;X<W;X++){f la=(X+.5f-W*.5f)/k->foc,sl=(k->hor-Y-.5f)/k->foc;f dx=cy-sy*la,dy=sy+cy*la;f vl=sqrtf(dx*dx+dy*dy+sl*sl);f vx=dx/vl,vy=dy/vl,vz=sl/vl;f*o=im+3*(Y*W+X);f zg=dep[Y*W+X]*vl;
  f best=zg;int id=-1;for(int s=0;s<ns;s++){const HK*q=S+s;f cxx=q->x-k->px,cyy=q->y-k->py,cz=q->z+q->h*.5f-k->pz;f tc=cxx*vx+cyy*vy+cz*vz;f d2=cxx*cxx+cyy*cyy+cz*cz-tc*tc;f R=q->h*.92f;if(d2>R*R)continue;f hw=sqrtf(R*R-d2);f t=fmaxf(1,tc-hw),te=fminf(best,tc+hw);
    for(int i=0;i<150&&t<te;i++){f d=sdw(q,k->px+vx*t,k->py+vy*t,k->pz+vz*t,1);if(d<t/k->foc*.35f){best=t;id=s;break;}t+=d*.72f;}}
  if(id<0){ // heykelin kuma dusen golgesi
   if(dep[Y*W+X]<1e8){f x=k->px+vx*zg,y=k->py+vy*zg,h=k->pz+vz*zg+.3f;f sh=1;for(int s=0;s<ns&&sh>.02f;s++){const HK*q=S+s;f cxx=q->x-x,cyy=q->y-y,cz=q->z+q->h*.5f-h;f tc=cxx*k->sx+cyy*k->sy+cz*k->sz;f d2=cxx*cxx+cyy*cyy+cz*cz-tc*tc;f R=q->h*.75f;if(tc<-R||d2>R*R)continue;f t=fmaxf(.5f,tc-R);for(int i=0;i<40&&t<tc+R;i++){f d=sdw(q,x+k->sx*t,y+k->sy*t,h+k->sz*t,0);sh=fminf(sh,cl(.5f+d/(t*.045f+.4f)*.5f,0,1));if(sh<.02f)break;t+=fmaxf(.5f,d*.8f);}
      f g=fabsf(sdw(q,x,y,h,0))/(q->h*.09f);if(g<1)sh=fminf(sh,.45f+.55f*g);}
     if(sh<.99f){f T=expf(-zg*k->dust*.9f);f m=1-(1-sh)*T*.78f;o[0]*=m;o[1]*=m+(1-m)*.06f;o[2]*=m+(1-m)*.16f;}}
   continue;}
  const HK*q=S+id;f x=k->px+vx*best,y=k->py+vy*best,h=k->pz+vz*best;f e=fmaxf(best/k->foc*.8f,q->h*.0006f);
  f d0=sdw(q,x,y,h,1);f nx=sdw(q,x+e,y,h,1)-d0,ny=sdw(q,x,y+e,h,1)-d0,nn=sdw(q,x,y,h+e,1)-d0;f l=1/sqrtf(nx*nx+ny*ny+nn*nn+1e-12f);nx*=l;ny*=l;nn*=l;
  f nl=fmaxf(0,nx*k->sx+ny*k->sy+nn*k->sz),sh=1;if(nl>0){f t=q->h*.012f;for(int i=0;i<34&&t<q->h*1.1f;i++){f d=sdw(q,x+nx*e*2+k->sx*t,y+ny*e*2+k->sy*t,h+nn*e*2+k->sz*t,0);sh=fminf(sh,d/(t*.035f));if(sh<.01f)break;t+=fmaxf(q->h*.005f,d*.8f);}sh=cl(sh,0,1);}
  f ao=0,a=1;for(int i=1;i<=4;i++){f r=q->h*.011f*i*i*.7f;ao+=a*(r-sdw(q,x+nx*r,y+ny*r,h+nn*r,0))/r;a*=.55f;}ao=cl(1-ao*.55f,.06f,1);
  f g=H(x,y);f dg=h-g;f n=n3(x/q->h*9,y/q->h*9,h/q->h*9),n2=n3(x/q->h*40,y/q->h*40,h/q->h*22+4);f al[3];f vr=.62f+.50f*n+.22f*(n2-.5f);f st=.90f+.14f*tri(h/q->h*13+n*1.6f);
  f sd=ss(.55f,.85f,nn+.25f*(n2-.5f))*.85f;sd=fmaxf(sd,ss(q->h*.05f*(.5f+n),0,dg));f dr=ss(.55f,.8f,n3(x/q->h*22,y/q->h*22,h/q->h*3.f))*.28f;
  f base[3]={.34f,.255f,.185f};for(int p=0;p<3;p++){al[p]=base[p]*vr*st*(1-dr);al[p]=al[p]*(1-sd)+k->alb[p]*.92f*sd;}
  f mu=vx*k->sx+vy*k->sy+vz*k->sz;f g1=powf(fmaxf(0,mu),7)*.45f+powf(fmaxf(0,mu),60)*.55f+powf(fmaxf(0,mu),600)*.5f;f zf=best/vl;f dn=k->dust*(expf(-fmaxf(-20,h-k->pz+10)/55)*.75f+.45f);f T=expf(-best*dn);f sv=.86f+.3f*fbm(zf*.004f+k->t*.03f,h*.01f,3);
  f bo=ao*fmaxf(0,.45f-.55f*nn)*.13f;
  for(int p=0;p<3;p++){f c=al[p]*(k->sun[p]*(nl*sh+bo*k->alb[p]*2)+k->sky[p]*ao*(.62f+.5f*nn));o[p]=c*T+(k->hz[p]+k->hs[p]*g1)*(1-T)*sv;}
  dep[Y*W+X]=zf;}}
