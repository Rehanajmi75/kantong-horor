// kamera peta: 3 lukisan bertingkat, kabut, cahaya merah. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC peta.c -o peta.so -lm
#include <math.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
typedef struct{const float*a;int w,h;float u0,v0,s;}L;
static inline void smp(const L*l,float u,float v,float*c){float x=CL((u-l->u0)*l->s-.5f,0,l->w-1.01f),y=CL((v-l->v0)*l->s-.5f,0,l->h-1.01f);int i=x,j=y;float f=x-i,g=y-j;const float*p=l->a+((long)j*l->w+i)*3,*q=p+l->w*3;for(int k=0;k<3;k++)c[k]+=(p[k]*(1-f)+p[k+3]*f)*(1-g)+(q[k]*(1-f)+q[k+3]*f)*g;}
static inline float nz(const float*n,int NW,int NH,float u,float q){float fu=floorf(u),fq=floorf(q);int x=((int)fu%NW+NW)%NW,y=((int)fq%NH+NH)%NH,x1=(x+1)%NW,y1=(y+1)%NH;u-=fu;q-=fq;return (n[y*NW+x]*(1-u)+n[y*NW+x1]*u)*(1-q)+(n[y1*NW+x]*(1-u)+n[y1*NW+x1]*u)*q;}
static inline float ss(float a,float b,float x){x=CL((x-a)/(b-a),0,1);return x*x*(3-2*x);}
// kam: cu,cv,S,rot | cam: tu,tv = titik; gl = kuat cahaya, gr = jari cahaya (px)
void peta(const L*A,const L*B,float mix,int aa,float cu,float cv,float S,float rot,float tu,float tv,float gl,float gr,float fo,float t,const float*F1,const float*F2,int NW,int NH,int W,int H,float*o){
 float co=cosf(rot),si=sinf(rot);
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float c[3]={0,0,0},d[3]={0,0,0};
  for(int a=0;a<aa;a++)for(int b=0;b<aa;b++){float X=x+(a+.5f)/aa-W/2.f,Y=y+(b+.5f)/aa-H/2.f,u=cu+(X*co-Y*si)/S,v=cv+(X*si+Y*co)/S;smp(A,u,v,c);if(mix>0)smp(B,u,v,d);}
  float n=1.f/(aa*aa),X=x+.5f-W/2.f,Y=y+.5f-H/2.f,u=cu+(X*co-Y*si)/S,v=cv+(X*si+Y*co)/S; for(int k=0;k<3;k++)c[k]=(c[k]*(1-mix)+d[k]*mix)*n;
  float m=nz(F1,NW,NH,(x+34*t)*.55f+u*22,y*.62f+v*22+300)*.6f+nz(F2,NW,NH,(x-19*t)*.95f+u*30,y*1.05f+v*30+90)*.4f; float al=ss(.44f,.92f,m)*fo;
  float dx=(u-tu)*S,dy=(v-tv)*S,r=sqrtf(dx*dx+dy*dy); float e=expf(-r*r/(2*gr*gr))*.75f+expf(-r/(gr*1.5f))*.45f; e*=gl*(.72f+.56f*m);
  float l=.3f*c[0]+.59f*c[1]+.11f*c[2]; float g=CL(e,0,1.3f); c[0]=c[0]*(1+1.15f*g)+(.13f+l*.55f)*g; c[1]=c[1]*(1-.30f*g)+.018f*g; c[2]=c[2]*(1-.46f*g)+.014f*g;
  float fc[3]={.33f+.16f*g,.37f-.10f*g,.42f-.17f*g}; float*q=o+((long)y*W+x)*3; for(int k=0;k<3;k++)q[k]=c[k]*(1-al)+fc[k]*al;}}
