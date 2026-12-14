#include "phase_buffered_draw.h"
#include <stddef.h>
#define WIDTH 208u
#define HEIGHT 20u
#define GEOMETRY (WIDTH|(HEIGHT<<16))
#define WORD(a) (*(const volatile uint32_t*)(uintptr_t)(a))
/* Capture the native format9 palette once. No guessed ARGB/RGB565 conversion:
 * the original phase color/rectangle adapters paint six pixels in this owned
 * surface before its first map. That same map captures and replaces them.
 * Only successful map+commit publishes the calibration. */
static struct {uint16_t color[6];uint32_t ready;}
 bn_phase_palette __attribute__((section(".data.phase_palette")))={{0},0};
/* Three completed horizontal spans, assembled before mapping on warm frames.
 * Avoid the old full-surface clear before restoring the marks. This reduces
 * intermediate writes; native compositor/vblank behaviour remains unchanged.
 * The row callbacks share the existing GUI context and palette. */
static uint16_t phase_spans[3][WIDTH]
 __attribute__((section(".data.phase_spans"),aligned(4)))={{0}};
static int owned(uint32_t h,unsigned row){
 if(row>1u||h<0x09d35764u||h>=0x09d39764u||((h-0x09d35764u)&63u))return 0;
 uint32_t b=WORD(h+28u);
 uint32_t physical=b&0x1fffffffu;
 return WORD(h)==GEOMETRY&&WORD(h+4u)==62u+row&&WORD(h+12u)==0&&
  (WORD(h+24u)&0x40000000u)&&physical>=0x08000000u&&physical<=0x0fffffe0u&&!(b&3u)&&
  (WORD(b)&0x40000000u)&&WORD(b+8u)==GEOMETRY&&WORD(b+28u)==0x0a4c78e4u;
}
static int calibrate(uint32_t h){
 static const uint32_t colors[6]={0,0xff003980u,0xff805100u,0xff949494u,0xff0000ffu,0xffffffffu};
 for(unsigned i=0;i<6u;i++){
  if(((uint32_t(*)(uint32_t,uint32_t,uint32_t))0x080f901cu)(h,1u,colors[i])||
     ((uint32_t(*)(uint32_t,uint32_t,uint32_t,uint32_t))0x080f9000u)(h,i,0u,0x00010001u))return 0;
 }
 return 1;
}
typedef uint32_t phase_pixel_pair __attribute__((__may_alias__));
static unsigned mod(unsigned n,unsigned d){
 /* Ordinary phase elapsed is normalized already. Bound malformed inputs too. */
 if(n<d)return n;
 unsigned r=0;
 for(unsigned i=0;i<32u;i++){
  unsigned carry=r>>31;r=(r<<1)|(n>>31);n<<=1;
  if(carry||r>=d)r-=d;
 }
 return r;
}
int bn_phase_draw_buffered(uint32_t handle,uint32_t bar,uint32_t elapsed,uint32_t row){
 if(!owned(handle,row))return 0;
 unsigned fresh=!bn_phase_palette.ready;
 if(fresh&&!calibrate(handle))return 0;
 uint16_t colors[6];
 if(!fresh)for(unsigned i=0;i<6u;i++)colors[i]=bn_phase_palette.color[i];
 uint16_t*target=0;uint32_t bytes=0;
 int valid=1,mapped=0;
 if(fresh){
  if(((int(*)(uint32_t,uint16_t**,uint32_t*))0x08c2c8e4u)(handle,&target,&bytes))return 0;
  mapped=1;
  valid=target&&!((uintptr_t)target&1u)&&bytes>=WIDTH*2u&&!(bytes&1u)&&bytes<=65536u;
  if(valid)valid=(uintptr_t)target<=UINTPTR_MAX-((HEIGHT-1u)*bytes+WIDTH*2u);
  if(valid)for(unsigned i=0;i<6u;i++)colors[i]=target[i];
 }
 if(valid){
  phase_pixel_pair *top=(phase_pixel_pair*)phase_spans[0],*axis=(phase_pixel_pair*)phase_spans[1],*bottom=(phase_pixel_pair*)phase_spans[2];
  uint32_t background=(uint32_t)colors[0]|((uint32_t)colors[0]<<16);
  uint32_t line=(uint32_t)colors[1u+row]|((uint32_t)colors[1u+row]<<16);
  for(unsigned x=0;x<WIDTH/2u;x++){
   top[x]=bottom[x]=background;axis[x]=line;
  }
  if(bar>=400u&&bar<=12000u){
   unsigned beat=bar>>2,e=mod(elapsed,bar),major=2160u+bar-e;
   /* At most six/at most four subtractions for these independently bounded
    * values. Pixel /20 is exact for every m<4320 (exhaustively checked). */
   while(major>=bar)major-=bar;
   unsigned minor=major;while(minor>=beat)minor-=beat;
   for(unsigned m=minor;m<4320u;m+=beat){
    unsigned x=(m*52429u)>>20;
    if(x<WIDTH)phase_spans[row?0u:2u][x]=colors[3];
   }
   for(unsigned m=major;m<4320u;m+=bar){
    unsigned x=(m*52429u)>>20;
    unsigned start=x?x-1u:0u,width=x?3u:2u;
    if(start<WIDTH&&width<=WIDTH-start)for(unsigned k=0;k<width;k++)
     phase_spans[0][start+k]=phase_spans[1][start+k]=phase_spans[2][start+k]=colors[4];
   }
   for(unsigned x=107u;x<110u;x++)phase_spans[0][x]=phase_spans[1][x]=phase_spans[2][x]=colors[5];
  }
 }
 if(!mapped){
  if(((int(*)(uint32_t,uint16_t**,uint32_t*))0x08c2c8e4u)(handle,&target,&bytes))return 0;
  valid=target&&!((uintptr_t)target&1u)&&bytes>=WIDTH*2u&&!(bytes&1u)&&bytes<=65536u;
  if(valid)valid=(uintptr_t)target<=UINTPTR_MAX-((HEIGHT-1u)*bytes+WIDTH*2u);
 }
 if(valid){
  size_t pitch=bytes/2u;
  for(unsigned y=0;y<HEIGHT;y++){
   uint16_t *dst=target+y*pitch;const uint16_t *src=phase_spans[y<9u?0u:y<11u?1u:2u];
   if(!((uintptr_t)dst&3u)){
    phase_pixel_pair *d=(phase_pixel_pair*)dst;const phase_pixel_pair *s=(const phase_pixel_pair*)src;
    /* 208 pixels = thirteen blocks of eight native words. Avoid one branch
     * and pointer updates per pair; every target pixel is still written once. */
    for(unsigned x=0;x<WIDTH/16u;x++){
     d[0]=s[0];d[1]=s[1];d[2]=s[2];d[3]=s[3];
     d[4]=s[4];d[5]=s[5];d[6]=s[6];d[7]=s[7];d+=8;s+=8;
    }
   }else for(unsigned x=0;x<WIDTH;x++)*dst++=*src++;
  }
 }
 /* A successful native map always receives exactly one matching commit,
  * including a rejected pitch. Map allocation/transport remains native. */
 int committed=((int(*)(uint32_t))0x08c2c984u)(handle)==0;
 if(valid&&committed&&fresh){
  for(unsigned i=0;i<6u;i++)bn_phase_palette.color[i]=colors[i];
  bn_phase_palette.ready=1;
 }
 return valid&&committed;
}
