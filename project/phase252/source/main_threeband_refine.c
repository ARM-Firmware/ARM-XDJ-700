/* Same PWV7 source ownership, max-pool intervals, response curves and palette
 * as ARM1.82/PE09. Independently scale resident PWV7 frequency envelopes;
 * a 5-bit Blue outline must not renormalise their amplitude column by column.
 * No cache, heap, I/O, new surface, audio processing or temporal filtering. */
#include <stdint.h>
typedef uint32_t U; typedef uint16_t H; typedef uint8_t B;
#define W(a) (*(volatile U *)(uintptr_t)(a))
#define F(a,t) ((t)(a))
#ifndef PE_DETAIL_STYLE
#define PE_DETAIL_STYLE 2
#endif
#ifndef PE_MAIN_SHAPE
#define PE_MAIN_SHAPE 1
#endif
#if PE_MAIN_SHAPE == 1
#include "main_threeband_heights.h"
#endif
typedef struct {volatile U base; U count; B *raw; const B *samples;} Record;
typedef struct {U signature,next,generation,over_next; H diagnostic,pad;
 volatile U draw_base; Record *volatile draw_record; Record main[4];} State;
#define S ((State *)0x080fc5e4u)
#define LUT(a) ((const B *)(a))
enum {LOW=0x02bc, MID=0xfd45, OVERLAP=0xb341, HIGH=0xf75a};
static inline __attribute__((always_inline)) U scale(U v,U a,U m){
 if(v==m)return a;
 if(!v)return 0;
 U n=v*a;
#if PE_DETAIL_STYLE >= 1
 n+=m>>1; /* Nearest pixel, at most half-pixel error; zero remains zero. */
#endif
 U q=(n*((const H *)0x080fc1e4u)[m])>>16;
 return q-(q*m>n);
}
static inline H *at(H *p,U pitch,U n){return (H *)((B *)p+n*pitch);}
static inline __attribute__((always_inline)) H *run(H *p,U pitch,U n,H color){
 U groups=n>>2,tail=n&3u;
 if(groups)do{*p=color;*at(p,pitch,1)=color;*at(p,pitch,2)=color;*at(p,pitch,3)=color;p=at(p,pitch,4);}while(--groups);
 while(tail--){*p=color;p=at(p,pitch,1);}return p;
}
void pe_threeband_main_draw(H *top,U pitch,U first,U zoom,U height,U amplitude,const H *selected){
 if(W(0x080f7f0cu)!=0x50313953u||!(W(0x080f7f10u)&8u)||!top||pitch!=1008u||
    height<5u||height>55u||!amplitude||amplitude>height||!zoom||zoom>16u||(zoom&(zoom-1u)))return;
 U base=W(0x0c0ce414u);if(!base)return;
 Record *r;
 if(S->draw_base!=base){
  r=0;for(U i=0;i<4u;i++)if(S->main[i].base==base){r=S->main+i;break;}
  S->draw_record=r;__asm__ volatile("":::"memory");S->draw_base=base;
 }else r=S->draw_record;
 U l,m,h,extent=amplitude;
 if(r&&r->base==base){
  if(first>=r->count||!r->samples)return;
  U end=r->count-first<zoom?r->count:first+zoom;
  const B *p=r->samples+first*3u,*stop=r->samples+end*3u;
  U pl=0,pm=0,ph=0;
  if(zoom==1u){pm=p[0];ph=p[1];pl=p[2];}
  else do{U vm=*p++,vh=*p++,vl=*p++;if(vl>pl)pl=vl;if(vm>pm)pm=vm;if(vh>ph)ph=vh;}while(p<stop);
  if(pl>127u)pl=127u;if(pm>127u)pm=127u;if(ph>127u)ph=127u;
#if PE_MAIN_SHAPE == 1
  /* Fixed absolute scale retains the original relative response of all three
   * curves (maxima 240/112/112). No per-column gain, no neighbour filtering. */
  if(height==50u||height==55u){
   const B (*table)[128]=main_heights[height==55u];
   l=table[0][pl];m=table[1][pm];h=table[2][ph];
  }else{l=scale(LUT(0x080fc564u)[pl],height,240u);m=scale(LUT(0x080fc4e4u)[pm],height,240u);h=scale(LUT(0x080fc464u)[ph],height,240u);}
#elif PE_MAIN_SHAPE == 2
  /* Comparison build only: linear channels without the inherited curves. */
  l=scale(pl,height,127u);m=scale(pm,height,127u);h=scale(ph,height,127u);
#else
  l=LUT(0x080fc564u)[pl];m=LUT(0x080fc4e4u)[pm];h=LUT(0x080fc464u)[ph];
#endif
#if PE_MAIN_SHAPE != 0
  extent=l>m?l:m;if(h>extent)extent=h;
  if(extent<amplitude){
   /* The native painter already filled the old Blue envelope. Restore only
    * its now-uncovered rows, including active/saved loop background. These
    * flags/colours are the native pre-waveform choices in both painters;
    * beat grid, cursor and reflection are still drawn by the native tail. */
   const H *flags=(const H *)(uintptr_t)W(0x0ba6ae60u);
   if(!flags)return;
   U flag=flags[first*4u];
   H background=(flag&8u)?0xb300u:(flag&16u)?0x3186u:0u;
   (void)run(at(top,pitch,height-amplitude),pitch,amplitude-extent,background);
  }
  if(!extent)return;
#endif
 }else{
  U color;
  if(selected){if((uintptr_t)selected!=0x080faa38u)return;color=*at(top,pitch,height-amplitude);}
  else{H sentinel=0;const H *p=F(0x080fa764u,const H *(*)(const H *,U,U))(&sentinel,first,zoom);if(p==&sentinel)return;color=*p;}
  l=LUT(0x080fc444u)[(color>>11)&31u];m=LUT(0x080fc404u)[(color>>5)&63u];h=LUT(0x080fc3e4u)[color&31u];
#if PE_MAIN_SHAPE == 0
 }
 {
#endif
  U maximum=l>m?l:m;if(h>maximum)maximum=h;if(!maximum)return;
  l=scale(l,amplitude,maximum);m=scale(m,amplitude,maximum);h=scale(h,amplitude,maximum);
 }
 U outer=l>m?l:m,overlap=l<m?l:m,inner=overlap>h?overlap:h;
 H *p=at(top,pitch,height-extent);
 p=run(p,pitch,outer>inner?outer-inner:0,l>=m?LOW:MID);
 p=run(p,pitch,overlap>h?overlap-h:0,OVERLAP);
 (void)run(p,pitch,h,HIGH);
#if PE_DETAIL_STYLE >= 2
 /* A band's real envelope can be hidden by the foreground fill. Expose its
  * exact vertical edge with one pixel; coincident edges retain high priority.
  * Never extend the native envelope or change the horizontal bin. */
 if(l)*at(top,pitch,height-l)=LOW;
 if(m)*at(top,pitch,height-m)=MID;
 if(h)*at(top,pitch,height-h)=HIGH;
#endif
}
