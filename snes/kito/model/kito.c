// Kito, a pangolin kid: a signed distance figure, posed by numbers, drawn by sphere tracing. nothing traced, nothing borrowed
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V; static V v(float x,float y,float z){V a={x,y,z};return a;}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static float len(V a){return sqrtf(dot(a,a));} static V nrm(V a){return mul(a,1/(len(a)+1e-9f));}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static float mx(float a,float b){return a>b?a:b;} static float mn(float a,float b){return a<b?a:b;}
static float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h);}
static float ell(V p,V c,V r){V q=sub(p,c);V a=v(q.x/r.x,q.y/r.y,q.z/r.z),b=v(a.x/r.x,a.y/r.y,a.z/r.z);float k0=len(a),k1=len(b);return k1<1e-6f?-mn(r.x,mn(r.y,r.z)):k0*(k0-1)/k1;}
static float cap(V p,V a,V b,float ra,float rb){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/(dot(ba,ba)+1e-9f),0,1);return len(sub(pa,mul(ba,h)))-(ra+(rb-ra)*h);}
static V rx(V p,float a){float c=cosf(a),s=sinf(a);return v(p.x,p.y*c-p.z*s,p.y*s+p.z*c);} static V rz(V p,float a){float c=cosf(a),s=sinf(a);return v(p.x*c-p.y*s,p.x*s+p.y*c,p.z);} static V ry(V p,float a){float c=cosf(a),s=sinf(a);return v(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);}
// pose: everything the skeleton needs
typedef struct{float ball,roll,lean,bob,yawtw,hx,hz;V footL,footR,handL,handR;float footpL,footpR;V tail[7];V sc[2][4];float blink,mouth,headp,squash;}P;
enum{SCALE=1,CREAM,SKIN,CLAW,WHITE,PUPIL,NOSE,SCARF,MOUTH,GLIDE};
static P g; static int fig; void figure(int f){fig=f;}
enum{CRAB=20,CLEG,GOLD,GOLDD,SEED,LEAF};
static float other(V p,int*m){float d=1e9,q;int id=0;
 #define U(e,i) q=e;if(q<d){d=q;id=i;}
 if(fig==1){float w=g.roll;V a=v(fabsf(p.x),p.y,p.z);float sg=p.x>0?1:-1;U(ell(p,v(0,0,.36f),v(.34f,.26f,.22f)),CRAB);
  for(int i=0;i<3;i++){float ph=w+i*2.1f+(sg>0?3.14f:0);V k=v(.42f+.03f*i,-.16f+.16f*i,.34f+.05f*mx(0,sinf(ph))),f=v(.52f+.05f*i,-.20f+.21f*i+.07f*cosf(ph),.03f+.08f*mx(0,sinf(ph)));U(cap(a,v(.26f,-.1f+.1f*i,.32f),k,.045f,.042f),CLEG);U(cap(a,k,f,.042f,.022f),CLEG);}
  float up=.06f*sinf(w+(sg>0?1.5f:0));V c=v(.46f,.26f,.58f+up);U(cap(a,v(.28f,.14f,.40f),v(.44f,.20f,.48f+up),.055f,.055f),CLEG);{V z=sub(a,c);float cl1=ell(z,v(0,0,0),v(.13f,.085f,.17f));cl1=mx(cl1,-(cap(z,v(-.01f,.02f,.05f),v(-.05f,.04f,.24f),.018f,.055f)));U(cl1,CRAB);}
  U(cap(a,v(.11f,.16f,.50f),v(.12f,.19f,.66f),.03f,.03f),CLEG);U(ell(a,v(.12f,.20f,.70f),v(.075f,.070f,.085f)),WHITE);U(ell(a,v(.105f,.262f,.69f),v(.034f,.02f,.05f)),PUPIL);{V z=sub(a,v(.12f,.22f,.775f));z=ry(z,-.45f);U(ell(z,v(0,0,0),v(.10f,.05f,.028f)),PUPIL);}U(ell(p,v(0,.25f,.36f),v(.09f,.03f,.03f)),PUPIL);}
 if(fig==2){V a=rz(sub(p,v(0,0,.45f)),g.roll);U(ell(a,v(0,0,0),v(.25f,.13f,.25f)),GOLD);U(ell(a,v(0,0,0),v(.17f,.165f,.17f)),SEED);for(int i=0;i<8;i++){float t=i*.7854f;V o=v(cosf(t),0,sinf(t));U(cap(a,mul(o,.24f),mul(o,.42f),.066f,.006f),GOLDD);}}
 if(fig==3){V a=rz(sub(p,v(0,0,.42f)),g.roll);float k=cl((a.z+.3f)/.7f,0,1);U(ell(a,v(0,0,-.04f),v(.26f*(1.15f-.55f*k),.17f*(1.15f-.55f*k),.34f)),SEED);{V z=rx(sub(a,v(.09f,0,.36f)),0);z=ry(z,.7f);U(ell(z,v(0,0,0),v(.15f,.05f,.075f)),LEAF);}}
 *m=id;return d*.85f;}
static float map(V p,int*m){float d=1e9,q;int id=0;if(fig)return other(p,m);
 #define U(e,i) q=e;if(q<d){d=q;id=i;}
 p.z-=g.bob;
 if(g.ball>.5f){V c=v(0,0,.29f);V a=rx(sub(p,c),g.roll);U(ell(a,v(0,0,0),v(.27f,.30f,.30f)),SCALE);U(cap(v(fabsf(a.x),a.y,a.z),v(.24f,.05f,.02f),v(.27f,.12f,-.03f),.05f,.045f),CREAM);*m=id;return d;}
 V b=p;b=rx(sub(b,v(0,0,.26f)),g.lean);b=add(b,v(0,0,.26f)); // body space leans
 V bt=rz(b,g.yawtw);
 float body=ell(bt,v(0,0,.37f),v(.195f,.18f,.23f));
 V h=sub(b,v(0,.04f+g.hx,.70f+g.hz));h=rx(h,g.headp);
 float head=ell(h,v(0,0,0),v(.225f,.215f,.205f));
 float sn=ell(h,v(0,.21f,-.075f),v(.095f,.155f,.075f));
 float face=smin(head,sn,.07f);
 // the scaly hood: a slightly bigger shell, open in front
 float hood=ell(h,v(0,-.02f,.02f),v(.250f,.238f,.225f)); hood=mx(hood,h.y*.80f-h.z*.62f-.028f); 
 for(int i=0;i<3;i++){float k=i*.085f;U(cap(h,v(0,-.12f-k*.8f,.20f-k*1.1f),v(0,-.27f-k*.62f,.235f-k*1.35f),.075f,.012f),SCALE);}
 U(hood,SCALE);U(face,CREAM);
 float back=ell(bt,v(0,-.030f,.375f),v(.222f,.20f,.25f));back=mx(back,bt.y-.035f-.05f*(bt.z-.37f));U(back,SCALE);U(body,CREAM);
 V s=v(fabsf(h.x),h.y,h.z);
 U(ell(s,v(.215f,-.01f,.045f),v(.035f,.06f,.075f)),SKIN);
 float e=ell(s,v(.098f,.155f,.045f),v(.066f,.060f,g.blink>.5f?.012f:.088f));U(e,WHITE);
 if(g.blink<.5f){U(ell(s,v(.086f,.196f,.040f),v(.047f,.032f,.068f)),PUPIL);}
 U(ell(h,v(0,.36f,-.045f),v(.042f,.034f,.034f)),NOSE);
 if(g.mouth>0){U(ell(h,v(0,.27f,-.140f),v(.055f,.055f,.035f*g.mouth)),MOUTH);}
 // limbs
 V hipL=v(-.105f,0,.24f),hipR=v(.105f,0,.24f);
 U(cap(p,hipL,add(g.footL,v(0,-.02f,.05f)),.085f,.062f),SKIN);U(cap(p,hipR,add(g.footR,v(0,-.02f,.05f)),.085f,.062f),SKIN);
 for(int i=0;i<2;i++){V f=i?g.footR:g.footL;V a=rx(sub(p,f),i?g.footpR:g.footpL);U(ell(a,v(0,.035f,.02f),v(.082f,.135f,.062f)),SKIN);for(int j=-1;j<2;j++)U(ell(a,v(j*.05f,.150f,.012f),v(.022f,.04f,.024f)),CLAW);}
 V shL=v(-.185f,.0f,.475f),shR=v(.185f,.0f,.475f);
 U(cap(b,shL,g.handL,.062f,.050f),SKIN);U(cap(b,shR,g.handR,.062f,.050f),SKIN);
 for(int i=0;i<2;i++){V f=i?g.handR:g.handL;U(ell(b,f,v(.070f,.070f,.070f)),SKIN);V o=nrm(sub(f,i?shR:shL));U(ell(b,add(f,mul(o,.065f)),v(.030f,.030f,.030f)),CLAW);}
 for(int i=0;i<6;i++){float r0=.150f-.021f*i,r1=.150f-.021f*(i+1);U(cap(p,g.tail[i],g.tail[i+1],r0,r1),SCALE);}
 // the scarf
 {V a=sub(b,v(0,.012f,.530f));a=rx(a,-.12f);float w=sqrtf(a.x*a.x+a.y*a.y)-.165f;U(sqrtf(w*w+a.z*a.z*.8f)-.050f,SCARF);}
 for(int i=0;i<2;i++)for(int j=0;j<3;j++){V a=g.sc[i][j],c=g.sc[i][j+1];V pa=sub(b,a),ba=sub(c,a);float t=cl(dot(pa,ba)/(dot(ba,ba)+1e-9f),0,1);V o=sub(pa,mul(ba,t));o.z*=.62f;o.x*=1.5f;U((len(o)-(.050f+.012f*(j+t)))*.62f,SCARF);}
 *m=id;return d*.9f;}
static V grad(V p){int m;float e=.004f;return nrm(v(map(v(p.x+e,p.y,p.z),&m)-map(v(p.x-e,p.y,p.z),&m),map(v(p.x,p.y+e,p.z),&m)-map(v(p.x,p.y-e,p.z),&m),map(v(p.x,p.y,p.z+e),&m)-map(v(p.x,p.y,p.z-e),&m)));}
static V hexc(unsigned c){return v(powf(((c>>16)&255)/255.f,2.2f),powf(((c>>8)&255)/255.f,2.2f),powf((c&255)/255.f,2.2f));}
// overlapping scales on a (u,v) sheet: returns 0 at the root .. 1 at the tip
static float scales(float u,float w,float*edge){float best=-1;*edge=0;for(int r=1;r>=-1;r--){float row=floorf(w)+r;float off=((int)row&1)?.5f:0;float cu=floorf(u-off+.5f)+off;float dx=u-cu,dy=w-row;float rr=sqrtf(dx*dx*1.5f+(dy-.05f)*(dy-.05f)*.85f);if(rr<.78f&&dy>-.35f){best=cl(dy/.85f+.15f,0,1);*edge=cl((rr-.52f)/.2f,0,1);return best;}}return .3f;}
static void surf(V p,int id,V*c,V*n){V q=p;q.z-=g.bob;
 if(id==SCALE){float u,w,e;V a;float s;
  if(g.ball>.5f){a=rx(sub(q,v(0,0,.29f)),g.roll);float th=atan2f(a.z,a.y);u=a.x*6.4f;w=th*1.91f;}
  else{V b=add(rx(sub(q,v(0,0,.26f)),g.lean),v(0,0,.26f));V h=rx(sub(b,v(0,.04f+g.hx,.70f+g.hz)),g.headp);
   if(len(h)<.36f&&h.z>-.16f){float rr=sqrtf(h.x*h.x+h.z*h.z);u=atan2f(h.x,h.z)*1.92f;w=atan2f(rr,h.y)*2.9f+20;}
   else if(b.y<-.20f&&b.z<.34f){u=atan2f(q.x,.12f+q.z*.2f)*2.6f;w=-q.y*8.5f+20;}
   else{u=atan2f(b.x,-b.y+.1f)*2.8f;w=-b.z*8.2f+20;}}
  s=scales(u,w,&e);V dk=hexc(0x7a1830),md=hexc(0xe0503c),lt=hexc(0xffb352);*c=s<.55f?add(mul(dk,1-s/.55f),mul(md,s/.55f)):add(mul(md,1-(s-.55f)/.45f),mul(lt,(s-.55f)/.45f));*c=add(mul(*c,1-.35f*e),mul(lt,.35f*e));n->z+=(.5f-s)*.35f;*n=nrm(*n);}
 else if(id==CREAM)*c=hexc(0xffdfae);else if(id==SKIN)*c=hexc(0xeda668);else if(id==CLAW)*c=hexc(0xfff6e2);else if(id==WHITE)*c=hexc(0xffffff);else if(id==PUPIL)*c=hexc(0x181830);else if(id==NOSE)*c=hexc(0x5a2636);else if(id==SCARF)*c=hexc(0x14c4b4);else if(id==MOUTH)*c=hexc(0xa02838);else if(id==CRAB){float sp=sinf(p.x*17)*sinf(p.z*19+p.y*11);*c=sp>.55f?hexc(0xc79bff):hexc(0x7a3fd0);}else if(id==CLEG)*c=hexc(0x9a62ea);else if(id==GOLD)*c=hexc(0xffc21e);else if(id==GOLDD)*c=hexc(0xff8a10);else if(id==SEED)*c=hexc(0xffe860);else if(id==LEAF)*c=hexc(0x58d048);else *c=v(1,1,1);}
// one picture: W x W dots, heading in radians (0 = back to the camera), pitch of the camera, size of the box in body heights
void draw(const float*pose,float head,float pitch,int W,float box,float base,int ss,float*out){memcpy(&g,pose,sizeof g);V L=nrm(v(-.55f,-.55f,.95f));V vd=v(0,cosf(pitch),-sinf(pitch)),up=v(0,sinf(pitch),cosf(pitch));V Lb=rz(L,-head);
 for(int y=0;y<W;y++)for(int x=0;x<W;x++){float R=0,G=0,B=0,A=0;for(int sy=0;sy<ss;sy++)for(int sx=0;sx<ss;sx++){
  float fx=((x+(sx+.5f)/ss)/W-.5f)*box,fz=base+(1-(y+(sy+.5f)/ss)/W)*box;V o=add(add(v(fx,0,0),mul(up,fz)),mul(vd,-2.2f));o=rz(o,-head);V d=rz(vd,-head);float t=0;int m=0;int hit=0;V p=o;
  for(int i=0;i<110;i++){p=add(o,mul(d,t));float q=map(p,&m);if(q<.0012f){hit=1;break;}t+=q;if(t>4.4f)break;}
  if(!hit)continue;V n=grad(p),c;surf(p,m,&c,&n);float df=cl(dot(n,Lb),0,1),sh=1;for(float s=.03f;s<.7f;){int mm;float q=map(add(p,mul(Lb,s)),&mm);sh=mn(sh,.5f+.5f*q/(.10f*s));if(sh<0){sh=0;break;}s+=cl(q,.015f,.08f);}
  float ao=0,sc=1;for(int i=1;i<5;i++){int mm;float h=.035f*i;ao+=(h-map(add(p,mul(n,h)),&mm))*sc;sc*=.72f;}ao=cl(1-3.0f*ao,.25f,1);
  float fr=powf(1-cl(-dot(n,d),0,1),3);float sp=(m==PUPIL||m==NOSE||m>=GOLD)?powf(cl(dot(n,nrm(sub(Lb,d))),0,1),24)*1.4f:(m==SCALE?powf(cl(dot(n,nrm(sub(Lb,d))),0,1),14)*.16f:0);
  float k=df*sh*1.55f;V am=mul(add(v(.34f,.42f,.58f),mul(v(.16f,.12f,.05f),n.z)),ao);V r=v(c.x*(k*1.02f+am.x)+sp+fr*.10f*ao,c.y*(k*.97f+am.y)+sp+fr*.12f*ao,c.z*(k*.84f+am.z)+sp+fr*.16f*ao);
  R+=r.x;G+=r.y;B+=r.z;A+=1;}
  float n=ss*ss;float*q=out+(y*W+x)*4;q[0]=A?R/A:0;q[1]=A?G/A:0;q[2]=A?B/A:0;q[3]=A/n;}}
int psize(void){return sizeof(P)/4;}
