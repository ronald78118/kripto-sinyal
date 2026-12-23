// gece denizi: duzlem izdusumu + dalga spektrumu + Fresnel yansima. cikti rgb24 stdout
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define W 1080
#define H 1920
#define MT 1600
#define CN 1024
#define NW 88
static unsigned char moon[MT*MT*4],star[W*H],cl[CN*CN],out[W*H*3];
static float kx[NW],kz[NW],am[NW],om[NW],ph[NW],lam[NW];
static float sm(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static float cloud(float x,float y){x-=floorf(x);y-=floorf(y);x*=CN;y*=CN;int i=x,j=y;float u=x-i,v=y-j;i&=CN-1;j&=CN-1;int a=(i+1)&(CN-1),b=(j+1)&(CN-1);
 return ((cl[j*CN+i]*(1-u)+cl[j*CN+a]*u)*(1-v)+(cl[b*CN+i]*(1-u)+cl[b*CN+a]*u)*v)/255.f;}
int main(int c,char**v){FILE*f;f=fopen("moon.raw","rb");fread(moon,1,sizeof moon,f);fclose(f);f=fopen("star.raw","rb");fread(star,1,sizeof star,f);fclose(f);f=fopen("cloud.raw","rb");fread(cl,1,sizeof cl,f);fclose(f);
 srand(11);for(int i=0;i<NW;i++){float q=(i+rand()/(float)RAND_MAX)/NW;lam[i]=.22f*powf(75/.22f,q);float th=(rand()/(float)RAND_MAX+rand()/(float)RAND_MAX+rand()/(float)RAND_MAX-1.5f)*1.25f+2.5f;float k=6.2832f/lam[i];kx[i]=k*sinf(th);kz[i]=k*cosf(th);om[i]=sqrtf(9.81f*k);ph[i]=rand()/(float)RAND_MAX*6.2832f;}
 const float F=5042,HZ=1130,cam=17;float t,D,cy,sea,sh;
 while(scanf("%f %f %f %f %f",&t,&D,&cy,&sea,&sh)==5){
  for(int i=0;i<NW;i++){float k=6.2832f/lam[i];float s=.030f*(lam[i]<3?1:powf(3/lam[i],.12f));am[i]=s/k*(lam[i]>6?sea:.75f+.25f*sea);}
  float cx=560+sh,R=D/2,big=R/480;float glow=.05f+.30f*powf(big,.8f),ML=1.5f;
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float r=0,g=0,b=0;float hy=y-HZ;
   if(hy<0){float e=-hy/HZ;float dx=x-cx,dy=y-cy,d=sqrtf(dx*dx+dy*dy);
    float haze=expf(-e*7);r=.0022f+.009f*haze;g=.0034f+.013f*haze;b=.0075f+.022f*haze;
    float dd=d>R?d-R:0;float gl=glow*(.16f*expf(-dd/(60+R*.35f))+.13f*expf(-dd/(260+R*.8f)));r+=gl*.80f;g+=gl*.86f;b+=gl;
    float st=star[y*W+x]/255.f*(1-haze)*(1-.7f*big);r+=st*.8f;g+=st*.8f;b+=st*.85f;
    if(d<R+1){float u=(dx/R*.5f+.5f)*(MT-2),q=(dy/R*.5f+.5f)*(MT-2);if(u<0)u=0;if(q<0)q=0;if(u>MT-2)u=MT-2;if(q>MT-2)q=MT-2;
      float step=MT/D;int n=step>1.5f?(int)(step+.5f):1;float s[4]={0,0,0,0};int cnt=0;for(int j=0;j<n;j++)for(int i=0;i<n;i++){int X=u+(i-n*.5f+.5f)*step/n,Y=q+(j-n*.5f+.5f)*step/n;X=X<0?0:X>=MT?MT-1:X;Y=Y<0?0:Y>=MT?MT-1:Y;unsigned char*p=moon+4*(Y*MT+X);for(int k=0;k<3;k++)s[k]+=p[k];cnt++;}
      if(n==1){int X=u,Y=q;float a=u-X,z=q-Y;for(int k=0;k<3;k++){unsigned char*p=moon+4*(Y*MT+X);s[k]=(p[k]*(1-a)+p[4+k]*a)*(1-z)+(p[4*MT+k]*(1-a)+p[4*MT+4+k]*a)*z;}}
      float al=R+.5f-d;al=al>1?1:al<0?0:al;float ex=sm(0,.42f,e);float m[3];for(int k=0;k<3;k++){float w=s[k]/cnt/255.f;m[k]=powf(w,2.6f)*.80f;}
      r=r*(1-al)+al*(m[0]*(.62f+.38f*ex)+.02f);g=g*(1-al)+al*(m[1]*(.40f+.58f*ex)+.022f);b=b*(1-al)+al*(m[2]*(.22f+.76f*ex)+.03f);}
    float px=x/1500.f+t*.004f,py=y/620.f;float n=cloud(px,py)*.65f+cloud(px*2.7f+.3f-t*.002f,py*2.4f)*.35f;float cd=sm(.52f,.86f,n)*(.35f+.65f*sm(0,.5f,1-e))*.8f;
    float lit=.003f+glow*(.30f*expf(-dd/(110+R*.45f))+.05f);r=r*(1-cd*.72f)+cd*lit*.95f;g=g*(1-cd*.72f)+cd*lit*.95f;b=b*(1-cd*.72f)+cd*lit;
   }else for(int ss=0;ss<2;ss++){float dy=(hy+.25f+.5f*ss)/F,dx=(x-540-sh*0)/F;float T=cam/dy,X=0,Z=0;float sx=0,sz=0,var=0,eta=0;
     for(int it=0;it<6;it++){X=T*dx;Z=T;float e=0;for(int i=NW-34;i<NW;i++){float fz=T/F/dy,w=1-sm(.25f,.6f,(fz*fabsf(kz[i])+T/F*fabsf(kx[i]))/6.2832f*1.0f);e+=w*am[i]*sinf(kx[i]*X+kz[i]*Z-om[i]*t+ph[i]);}eta=e;T=T*.3f+.7f*(cam-e)/dy;}
     float fz=T/F/dy;float S0=0,S1=0,VA=0;
     #pragma omp simd reduction(+:S0,S1,VA)
     for(int i=0;i<NW;i++){float q=(fz*fabsf(kz[i])+T/F*fabsf(kx[i]))/6.2832f;q=(q-.2f)/.4f;q=q<0?0:q>1?1:q;float w=1-q*q*(3-2*q);float p=kx[i]*X+kz[i]*Z-om[i]*t+ph[i];float cc=am[i]*cosf(p);S0+=w*cc*kx[i];S1+=w*cc*kz[i];VA+=(1-w*w)*am[i]*am[i]*.5f*(kx[i]*kx[i]+kz[i]*kz[i]);}
     sx=S0;sz=S1;var=VA+.0009f;
     float nl=1/sqrtf(1+sx*sx+sz*sz),nx=-sx*nl,ny=nl,nz=-sz*nl;float dl=1/sqrtf(dx*dx+dy*dy+1);float vx=dx*dl,vy=-dy*dl,vz=dl;float cs=-(vx*nx+vy*ny+vz*nz);float back=cs<0?1:0;if(cs<.03f)cs=.03f;
     float rx=vx+2*cs*nx,ry=vy+2*cs*ny,rz=vz+2*cs*nz;if(ry<0)ry=-ry*.5f;float ce=sqrtf(cs*cs+var*.6f);if(ce>1)ce=1;float fr=.02f+.98f*powf(1-ce,5);
     float me=(HZ-cy)/F,mx=(cx-540)/F,rm=R/F;float ax=rx/rz-mx,ay=ry/rz-me;float s2x=var*.35f*4*(dy*dy+.002f)+1e-6f,s2y=var*.65f*4+1e-6f;
     float bx=sqrtf(rm*rm+s2x*2),by=sqrtf(rm*rm+s2y*2);float q=ax*ax/(bx*bx)+ay*ay/(by*by);float spec=rm*rm/(bx*by)*(1-sm(.45f,1.45f,q)*1)*1.0f;if(q>2.2f)spec=0;
     float el=ry/sqrtf(rx*rx+rz*rz);float hz=expf(-el*9);float da=sqrtf(ax*ax+ay*ay);float g2=glow*(.20f*expf(-da/(.05f+rm*.9f))+.10f*expf(-da/.35f));
     float e2=sm(0,.09f,me+rm*.3f);float R_=.0022f+.009f*hz+g2*.8f+spec*ML*.80f,G_=.0034f+.013f*hz+g2*.86f+spec*ML*(.60f+.1f*e2),B_=.0075f+.022f*hz+g2+spec*ML*(.42f+.18f*e2);
     float dr=.0004f+.004f*glow,dg=.0014f+.016f*glow,db=.0028f+.022f*glow;float crest=sm(.1f,1.8f,eta/(.35f+sea*.35f))*.35f*glow;
     float a=expf(-T/9000);float rr=fr*R_+(1-fr)*(dr+crest*.02f),gg=fr*G_+(1-fr)*(dg+crest*.05f),bb=fr*B_+(1-fr)*(db+crest*.06f);
     r+=.5f*(rr*a+(1-a)*.011f);g+=.5f*(gg*a+(1-a)*.0155f);b+=.5f*(bb*a+(1-a)*.027f);}
   unsigned char*o=out+3*(y*W+x);float vg=1-.28f*(powf((x-540)/760.f,2)+powf((y-960)/1350.f,2));float C[3]={r,g,b};unsigned h=(x*374761393u+y*668265263u+(unsigned)(t*30+.5f)*2246822519u);h=(h^(h>>13))*1274126177u;h^=h>>16;float gn=((h&1023)/1023.f+((h>>10)&1023)/1023.f-1)*3.6f;
   for(int k=0;k<3;k++){float z=C[k]*vg*1.32f;z=(z*(2.51f*z+.03f))/(z*(2.43f*z+.59f)+.14f);z=255*powf(z<0?0:z>1?1:z,1/2.2f)+gn;o[k]=z<0?0:z>255?255:z;}}
  fwrite(out,1,sizeof out,stdout);fflush(stdout);}
}
