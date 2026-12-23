// alat peta: label komponen, jarak euklid. gcc -O3 -march=native -fopenmp -shared -fPIC alat.c -o alat.so -lm
#include <math.h>
#include <stdlib.h>
static int f(int*p,int a){while(p[a]!=a){p[a]=p[p[a]];a=p[a];}return a;}
int label(const unsigned char*m,int h,int w,int*L){int*p=malloc(sizeof(int)*((long)h*w/2+2)),n=0;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){long i=(long)y*w+x;L[i]=0;if(!m[i])continue;int a=x?L[i-1]:0,b=y?L[i-w]:0;
  if(a&&b){a=f(p,a);b=f(p,b);if(a<b)p[b]=a;else p[a]=b;L[i]=a<b?a:b;}else if(a||b)L[i]=a?a:b;else{p[++n]=n;L[i]=n;}}
 int*q=calloc(n+1,sizeof(int)),k=0;for(int i=1;i<=n;i++)if(f(p,i)==i)q[i]=++k;for(int i=1;i<=n;i++)q[i]=q[f(p,i)];
 for(long i=0;i<(long)h*w;i++)if(L[i])L[i]=q[L[i]];free(p);free(q);return k;}
static void d1(const float*g,float*d,int*v,float*z,int n){int k=0;v[0]=0;z[0]=-1e20f;z[1]=1e20f;
 for(int q=1;q<n;q++){float s;do{int r=v[k];s=((g[q]+(float)q*q)-(g[r]+(float)r*r))/(2.f*(q-r));}while(s<=z[k]&&--k>=0);k++;v[k]=q;z[k]=s;z[k+1]=1e20f;}
 k=0;for(int q=0;q<n;q++){while(z[k+1]<q)k++;int r=v[k];d[q]=(float)(q-r)*(q-r)+g[r];}}
// d2: masuk 0 pada sumber (atau nilai subpiksel kuadrat), 1e10 lainnya; keluar jarak kuadrat
void edt(float*a,int h,int w){
 #pragma omp parallel
 {int m=h>w?h:w;float*g=malloc(4*m),*d=malloc(4*m),*z=malloc(4*(m+1));int*v=malloc(4*m);
 #pragma omp for
 for(int x=0;x<w;x++){for(int y=0;y<h;y++)g[y]=a[(long)y*w+x];d1(g,d,v,z,h);for(int y=0;y<h;y++)a[(long)y*w+x]=d[y];}
 #pragma omp for
 for(int y=0;y<h;y++){float*r=a+(long)y*w;for(int x=0;x<w;x++)g[x]=r[x];d1(g,d,v,z,w);for(int x=0;x<w;x++)r[x]=d[x];}
 free(g);free(d);free(z);free(v);}}
