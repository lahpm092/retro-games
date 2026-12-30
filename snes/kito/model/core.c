// light transport on the height field, and the exact renderer the console runs
#include <math.h>
#include <stdint.h>
#include <string.h>
#define N 256
static float hs(const float*H,float x,float y){int xi=(int)floorf(x),yi=(int)floorf(y);float fx=x-xi,fy=y-yi;
 #define G(a,b) H[((b)&255)*N+((a)&255)]
 return (G(xi,yi)*(1-fx)+G(xi+1,yi)*fx)*(1-fy)+(G(xi,yi+1)*(1-fx)+G(xi+1,yi+1)*fx)*fy;}
// soft sun visibility. H in cells, d = unit direction to the light, spread = tangent of its radius
void sunvis(const float*H,float dx,float dy,float dz,float spread,float*out){float hl=sqrtf(dx*dx+dy*dy);if(hl<1e-3)hl=1e-3;float ux=dx/hl,uy=dy/hl,tz=dz/hl;
 for(int y=0;y<N;y++)for(int x=0;x<N;x++){float h=H[y*N+x]+.25f,v=1;for(float t=.8f;t<130;t*=1.035f,t+=.35f){float zr=h+tz*t;if(zr>52)break;float q=(zr-hs(H,x+ux*t,y+uy*t))/(spread*t+.15f);q=.5f+.5f*q;if(q<v){v=q;if(v<=0){v=0;break;}}}out[y*N+x]=v>1?1:v;}}
void ao(const float*H,float*out){for(int y=0;y<N;y++)for(int x=0;x<N;x++){float s=0;for(int a=0;a<24;a++){float c=cosf(a*.2618f),d=sinf(a*.2618f),m=0,h=H[y*N+x];for(float t=1;t<26;t*=1.25f){float q=(hs(H,x+c*t,y+d*t)-h)/t;if(q>m)m=q;}s+=1-m/sqrtf(1+m*m);}out[y*N+x]=s/24;}}
// ---- the renderer. every ray is a list of cell offsets; T says how high a cell must be to show in a row
// off: [A][K] cell offsets for height, offc for colour. band[k] picks the maps. two[k]: this step paints two rows at a time
long ops[4];
void render(const uint8_t*Hm,const uint8_t*Cm,const int32_t*off,const int32_t*offc,const int32_t*offd,int K,int A,const uint8_t*band,const uint8_t*two,const uint8_t*pri,const uint8_t*T,int R,int cols,int cam,int a0,uint8_t*fb,uint8_t*clip){
 for(int c=0;c<cols;c++){int a=((a0+c)%A+A)%A,y=R-1;uint8_t*o=fb+c*R;
  for(int k=0;k<K;k++){const uint8_t*H=Hm+(long)(band[k]>0)*65536,*C=Cm+(long)band[k]*65536;uint16_t p=cam+off[a*K+k],q[2]={cam+offc[a*K+k],cam+offd[a*K+k]};int e=0;uint8_t h=H[p];const uint8_t*t=T+k*(R+1);
   if(clip)clip[c*K+k]=y+1;
   ops[0]++;
   while(y>=0&&h>=t[y+1]){uint8_t v=C[q[e]]|(pri[k]?128:0);e^=1;*o++=v;y--;ops[1]++;if(two[k]&&y>=0){*o++=v;y--;ops[2]++;}}
  }
  while(y-->=0)*o++=0;}
}
