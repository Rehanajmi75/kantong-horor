// kernel render 2D: kamera, paralaks, goyang, kabut, cahaya. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC k.c -o k.so -lm
#include <math.h>
#include <string.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
static int W,H,NW,NH; static const float *F1,*F2,*VIG;
void init(int w,int h,int nw,int nh,const float*f1,const float*f2,const float*v){W=w;H=h;NW=nw;NH=nh;F1=f1;F2=f2;VIG=v;}
static inline float s1(const float*m,float x,float y){x=CL(x,0,W-1.001f);y=CL(y,0,H-1.001f);int a=x,b=y;float f=x-a,g=y-b;const float*p=m+b*W+a;return (p[0]*(1-f)+p[1]*f)*(1-g)+(p[W]*(1-f)+p[W+1]*f)*g;}
static inline float nz(const float*n,float u,float q){float fu=floorf(u),fq=floorf(q);int x=((int)fu%NW+NW)%NW,y=((int)fq%NH+NH)%NH,x1=(x+1)%NW,y1=(y+1)%NH;u-=fu;q-=fq;return (n[y*NW+x]*(1-u)+n[y*NW+x1]*u)*(1-q)+(n[y1*NW+x]*(1-u)+n[y1*NW+x1]*u)*q;}
static inline float fog(float sx,float sy,float t,float v,float k){float w=7*sinf(t*.25f)+300;return .6f*nz(F1,(sx+v*t)*k,sy*k*1.2f+w)+.4f*nz(F2,(sx-v*.55f*t)*k*1.7f,sy*k*2.04f+w);}
static inline float ss(float a,float b,float x){x=CL((x-a)/(b-a),0,1);return x*x*(3-2*x);}
typedef struct{
 const float*im,*depth,*sky,*fm; float cx,cy,z,hx,hy,px,py,t;
 int ns; const float*sm[12]; float sp[12][6];      // cx,cy,R,amp,speed,phase
 int nj; const float*jm[8]; float jp[8][5];        // dx,dy,th,cx,cy
 int nl; float lp[8][6];                            // cx,cy,sigma,r,g,b
 int nb; const float*bm[4]; float bp[4][3];         // mask cahaya: gain rgb
 const float*sh; float sdx,sdy,sa; const float*occ; // bayangan
 float g[3],fc[3]; float fa1,fa2,skya,skyv,v1,v2;
}S;
void scene(const S*s,float*o){
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float sx=(x-W/2+s->hx)/s->z+s->cx, sy=(y-H/2+s->hy)/s->z+s->cy;
  float d=s1(s->depth,sx,sy)-.35f; sx+=d*s->px; sy+=d*s->py;
  float ox=0,oy=0;
  for(int i=0;i<s->ns;i++){float m=s1(s->sm[i],sx,sy); if(m<.004f)continue; const float*p=s->sp[i];
   float dx=sx-p[0],dy=sy-p[1],r=sqrtf(dx*dx+dy*dy)+1,an=atan2f(dy,dx);
   float k=m*powf(CL(r/p[2],0,1.2f),1.6f)*p[3]*(sinf(s->t*p[4]+p[5]+an*1.3f)+.45f*sinf(s->t*p[4]*1.9f+an*3.1f+p[5]*2));
   ox-=dy/r*k; oy+=dx/r*k;}
  for(int i=0;i<s->nj;i++){float m=s1(s->jm[i],sx,sy); if(m<.004f)continue; const float*p=s->jp[i];
   ox+=m*(p[0]-p[2]*(sy-p[4])); oy+=m*(p[1]+p[2]*(sx-p[3]));}
  float qx=CL(sx+ox,0,W-1.001f),qy=CL(sy+oy,0,H-1.001f); int a=qx,b=qy; float f=qx-a,g=qy-b,c[3]; const float*q=s->im+(b*W+a)*3;
  for(int k=0;k<3;k++)c[k]=(q[k]*(1-f)+q[k+3]*f)*(1-g)+(q[W*3+k]*(1-f)+q[W*3+k+3]*f)*g;
  if(s->skya>0){float m=s1(s->sky,qx,qy); if(m>.01f){float n=1+m*(fog(sx,sy,s->t,s->skyv,.8f)-.52f)*s->skya; for(int k=0;k<3;k++)c[k]*=n;}}
  if(s->sa>0){float m=s1(s->sh,sx-s->sdx,sy-s->sdy)*s->sa*(1-s1(s->occ,sx,sy)); for(int k=0;k<3;k++)c[k]*=1-m;}
  for(int i=0;i<s->nb;i++){float m=s1(s->bm[i],sx,sy); for(int k=0;k<3;k++)c[k]+=c[k]*m*s->bp[i][k];}
  for(int i=0;i<s->nl;i++){const float*p=s->lp[i]; float dx=sx-p[0],dy=sy-p[1],e=(dx*dx+dy*dy)/(2*p[2]*p[2]); if(e<9){e=expf(-e);for(int k=0;k<3;k++)c[k]+=e*p[3+k];}}
  float m=s1(s->fm,sx,sy),al=0; if(m>.004f)al=m*(ss(.38f,.88f,fog(sx,sy,s->t,s->v1,.62f))*s->fa1+ss(.48f,.95f,fog(sx+400,sy+200,s->t,s->v2,.42f))*s->fa2);
  float*r=o+(y*W+x)*3; for(int k=0;k<3;k++)r[k]=c[k]*s->g[k]*(1-al)+al*s->fc[k];
 }}
void finish(const float*a,const float*b,float mix,float fade,unsigned seed,const float*dust,int nd,unsigned char*out){
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++){unsigned r=seed*2654435761u^(y*40503u+977u);
  for(int x=0;x<W;x++){int i=(y*W+x)*3; r^=r<<13;r^=r>>17;r^=r<<5; float n=((r&1023)+((r>>10)&1023)+((r>>20)&1023))/1535.f-1; float add=0;
   for(int j=0;j<nd;j++){const float*p=dust+j*4;float dx=x-p[0],dy=y-p[1],R=p[2]*3;if(dx<R&&dx>-R&&dy<R&&dy>-R)add+=p[3]*expf(-(dx*dx+dy*dy)/(2*p[2]*p[2]));}
   static const float dc[3]={.62f,.62f,.55f};
   for(int k=0;k<3;k++){float c=(b?a[i+k]*(1-mix)+b[i+k]*mix:a[i+k])+add*dc[k]; c=(c*VIG[y*W+x]+n*.012f)*fade; out[i+k]=CL(c,0,1)*255+.5f;}
  }}}
