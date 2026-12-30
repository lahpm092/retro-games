// headless libretro runner: run core rom frames [-i script] [-v raw.rgb] [-a out.wav] [-s f1,f2,..:prefix] [-m addr:len dump each frame wram]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>
#include <dlfcn.h>
#include "libretro.h"
static unsigned W,H; static int fmt=0; static uint8_t rgb[1024*1024*3]; static int16_t*au; static size_t na,ca; static uint16_t pad;
static void lg(enum retro_log_level l,const char*f,...){if(l<RETRO_LOG_ERROR)return;va_list a;va_start(a,f);vfprintf(stderr,f,a);va_end(a);}
static bool env(unsigned c,void*d){switch(c){
 case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:fmt=*(int*)d;return true;
 case RETRO_ENVIRONMENT_GET_LOG_INTERFACE:((struct retro_log_callback*)d)->log=lg;return true;
 case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:*(const char**)d="/tmp";return true;
 case RETRO_ENVIRONMENT_GET_CAN_DUPE:*(bool*)d=true;return true;}
 return false;}
static void vid(const void*p,unsigned w,unsigned h,size_t pitch){if(!p)return;W=w;H=h;uint8_t*o=rgb;
 for(unsigned y=0;y<h;y++){const uint8_t*r=(const uint8_t*)p+y*pitch;for(unsigned x=0;x<w;x++){int R,G,B;
  if(fmt==RETRO_PIXEL_FORMAT_XRGB8888){uint32_t v=((uint32_t*)r)[x];R=v>>16&255;G=v>>8&255;B=v&255;}
  else if(fmt==RETRO_PIXEL_FORMAT_RGB565){uint16_t v=((uint16_t*)r)[x];R=(v>>11)*255/31;G=(v>>6&31)*255/31;B=(v&31)*255/31;}
  else{uint16_t v=((uint16_t*)r)[x];R=(v>>10&31)*255/31;G=(v>>5&31)*255/31;B=(v&31)*255/31;}
  *o++=R;*o++=G;*o++=B;}}}
static size_t aub(const int16_t*d,size_t n){if(na+n*2>ca){ca=(na+n*2)*2;au=realloc(au,ca*2);}memcpy(au+na,d,n*4);na+=n*2;return n;}
static void aus(int16_t l,int16_t r){int16_t d[2]={l,r};aub(d,1);}
static void pol(void){} static int16_t inp(unsigned p,unsigned d,unsigned i,unsigned id){if(p||d!=RETRO_DEVICE_JOYPAD)return 0;if(id==RETRO_DEVICE_ID_JOYPAD_MASK)return pad;return pad>>id&1;}
static FILE*dfile,*wfile;int main(int c,char**v){void*h=dlopen(v[1],RTLD_NOW);if(!h){puts(dlerror());return 1;}
#define S(n) typeof(n)*p_##n=dlsym(h,#n)
 S(retro_set_environment);S(retro_set_video_refresh);S(retro_set_audio_sample);S(retro_set_audio_sample_batch);S(retro_set_input_poll);S(retro_set_input_state);S(retro_init);S(retro_load_game);S(retro_run);S(retro_get_system_av_info);S(retro_get_memory_data);
 p_retro_set_environment(env);p_retro_set_video_refresh(vid);p_retro_set_audio_sample(aus);p_retro_set_audio_sample_batch(aub);p_retro_set_input_poll(pol);p_retro_set_input_state(inp);p_retro_init();
 FILE*f=fopen(v[2],"rb");fseek(f,0,2);long n=ftell(f);rewind(f);void*b=malloc(n);if(fread(b,1,n,f)){}fclose(f);
 struct retro_game_info g={v[2],b,n,0};if(!p_retro_load_game(&g)){puts("load failed");return 1;}
 int N=atoi(v[3]);FILE*fv=0;char*aw=0,*sh=0,*pre="/tmp/f";static struct{int f,a,n;long v;}pk[512];int np_=0;static struct{int a,b,m;}sc[4096];int ns=0;int ma=-1,ml=0;
 for(int i=4;i<c;i+=2){if(!strcmp(v[i],"-v"))fv=fopen(v[i+1],"wb");if(!strcmp(v[i],"-a"))aw=v[i+1];if(!strcmp(v[i],"-s"))sh=v[i+1];if(!strcmp(v[i],"-p"))pre=v[i+1];if(!strcmp(v[i],"-D")){dfile=fopen(v[i+1],"wb");}
  if(!strcmp(v[i],"-W"))wfile=fopen(v[i+1],"wb");
  if(!strcmp(v[i],"-P")){char*t=strtok(strdup(v[i+1]),",");while(t){char hx[32];sscanf(t,"%d:%x:%31s",&pk[np_].f,&pk[np_].a,hx);pk[np_].n=(strlen(hx)+1)/2;pk[np_].v=strtol(hx,0,16);np_++;t=strtok(0,",");}}   // poke frame:addr:value, low byte first
  if(!strcmp(v[i],"-m"))sscanf(v[i+1],"%x:%d",&ma,&ml);
  if(!strcmp(v[i],"-i")){char*t=strtok(strdup(v[i+1]),",");while(t){sscanf(t,"%d-%d:%x",&sc[ns].a,&sc[ns].b,&sc[ns].m);ns++;t=strtok(0,",");}}}
 for(int k=0;k<N;k++){pad=0;for(int i=0;i<ns;i++)if(k>=sc[i].a&&k<=sc[i].b)pad|=sc[i].m;for(int i=0;i<np_;i++)if(pk[i].f==k){uint8_t*m=p_retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);for(int j=0;j<pk[i].n;j++)m[pk[i].a+j]=pk[i].v>>(8*j);}
  p_retro_run();
  if(fv){int hh=H>224?224:H;fwrite(rgb+(H>224?(H-224)/2:0)*W*3,1,W*hh*3,fv);}
  if(dfile){uint8_t*m=p_retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);static int last=-1;int sw=m[0x22]|m[0x23]<<8;if(sw!=last){last=sw;fwrite(&k,4,1,dfile);fwrite(m,1,0x4000,dfile);}}
  if(wfile)fwrite(p_retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM),1,0x7000,wfile);
  if(ma>=0){uint8_t*m=p_retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);printf("%d:",k);for(int i=0;i<ml;i++)printf(" %02x",m[ma+i]);puts("");}
  if(sh){char*t=sh;while(*t){int q=strtol(t,&t,10);if(q==k){char nm[256];sprintf(nm,"%s%05d.ppm",pre,k);FILE*o=fopen(nm,"wb");fprintf(o,"P6 %u %u 255\n",W,H);fwrite(rgb,3,W*H,o);fclose(o);}if(*t)t++;}}}
 struct retro_system_av_info ai;p_retro_get_system_av_info(&ai);
 {uint8_t*m=p_retro_get_memory_data(RETRO_MEMORY_VIDEO_RAM);char*q=getenv("VRAM");if(q&&m){FILE*o=fopen(q,"wb");fwrite(m,1,65536,o);fclose(o);}}
 if(aw){FILE*o=fopen(aw,"wb");uint32_t d=na*2,r=ai.timing.sample_rate+.5,x;fwrite("RIFF",1,4,o);x=36+d;fwrite(&x,4,1,o);fwrite("WAVEfmt ",1,8,o);x=16;fwrite(&x,4,1,o);uint16_t s=1;fwrite(&s,2,1,o);s=2;fwrite(&s,2,1,o);fwrite(&r,4,1,o);x=r*4;fwrite(&x,4,1,o);s=4;fwrite(&s,2,1,o);s=16;fwrite(&s,2,1,o);fwrite("data",1,4,o);fwrite(&d,4,1,o);fwrite(au,2,na,o);fclose(o);}
 fprintf(stderr,"%ux%u fps %.4f rate %.1f\n",W,H,ai.timing.fps,ai.timing.sample_rate);return 0;}
