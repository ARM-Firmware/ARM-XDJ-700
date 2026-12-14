/* SMALL overview only. The stock 080f8d00 bridge supplies one native column,
 * byte pitch and source-bin index. No heap, I/O, surfaces, timing or new data.
 * Preserve the native 400-bin/500-pixel timeline and 34-row amplitude envelope.
 */
#include <stdint.h>
typedef uint32_t U;typedef uint16_t H;typedef uint8_t B;
#define W(a) (*(const volatile U*)(uintptr_t)(a))
#define BYTE(a) (*(const volatile B*)(uintptr_t)(a))
#define FN(a,t) ((t)(a))
/* A ratio cannot exceed the native 34-pixel envelope. Six decisions suffice;
 * all products are <=63*39525, so no wrap or full-width divide helper. */
static inline __attribute__((always_inline)) U quotient(U numerator,U denominator){
 U q=0,threshold;
 /* Bounded restoring division with six fixed decisions. Unrolling avoids
  * a multiply/loop and the q<=34 test at every bit. The caller proves N<=34D. */
 #define TAKE(BIT,SHIFT) threshold=denominator<<(SHIFT);if(numerator>=threshold){numerator-=threshold;q|=(BIT);}
 TAKE(32u,5u);TAKE(16u,4u);TAKE(8u,3u);TAKE(4u,2u);TAKE(2u,1u);TAKE(1u,0u);
 #undef TAKE
 return q;
}
static H*run(H*p,U pitch,U n,H color,U preserve_sentinel){
 while(n--){if(!preserve_sentinel||*p!=0x477fu)*p=color;p=(H*)((B*)p+pitch);}
 return p;
}
void pe_overview_threeband_draw(H*top,U pitch,U column){
 if(W(0x080f7f0cu)!=0x50313953u||!(W(0x080f7f10u)&8u)||!top||
    ((uintptr_t)top&1u)||(pitch&1u)||pitch<1000u||pitch>4096u||column>=400u||
    (uintptr_t)top>UINT32_MAX-33u*pitch)return;
 U amplitude=BYTE(0x0ba3bcccu+column*2u);
 if(!amplitude)return;
 U height=amplitude>=26u?34u:(amplitude*17u)/13u;
 U track=W(0x0c0e71ccu),source=W(0x0c0e71c8u)&0x00ffffffu;
 U low=0,mid=0,high=0,found=0;
 const U cache[2]={0x080ff080u,0x080ff810u};
 for(U n=0;n<2u;n++){
  U at=cache[n],stamp=W(at);
  if(!stamp||(stamp&1u)||W(at+4u)!=source||W(at+8u)!=track)continue;
  U index=at+12u+column*3u;
  mid=BYTE(index);high=BYTE(index+1u);low=BYTE(index+2u);
  if(W(at)!=stamp)return; /* Native producer uses odd=publishing/even=ready. */
  found=1;break;
 }
 if(!found){
  const H*sentinel=(const H*)0x0e7355ecu;
  const H*p=FN(0x080fb6a0u,const H*(*)(const H*,U))(sentinel,column);
  if(p==sentinel)return;
  U c=*p;
  low=((c>>11)*127u)/31u;mid=(((c>>5)&63u)*127u)/63u;high=((c&31u)*127u)/31u;
 }
 /* The three PWV6 channels share the same quantisation. Remove the inherited
  * 98:32:25 display bias that makes low/blue dominate. Hamilton rounding
  * allocates the exact existing height with minimum aggregate rounding error.
  * Zero-energy bands cannot receive a remainder pixel. No minimum-band boost.
  */
 U weight[3]={low,mid,high};
 U total=weight[0]+weight[1]+weight[2],rows[3]={0,0,0};
 if(total){
  U rem[3],used=0;
  for(U n=0;n<3u;n++){U scaled=height*weight[n];rows[n]=quotient(scaled,total);rem[n]=scaled-rows[n]*total;used+=rows[n];}
  U left=height-used;
  /* The sum of three remainders is <3*total: at most two iterations. */
  for(U n=0;n<left;n++){
   U best=0;for(U i=1;i<3u;i++)if(rem[i]>rem[best])best=i;
   rows[best]++;rem[best]=0;
  }
 }else height=0; /* ARM1.82 clears zero-energy metadata, including a stale Blue outline. */
 U bright=FN(0x08cfa630u,U(*)(void))()||BYTE(0x0ba3bccdu+column*2u)>5u;
 H low_color=bright?0x041eu:0x039du;
 H mid_color=bright?0xfe66u:0xedc5u;
 H high_color=bright?0xffffu:0xef7du;
 /* Match the original sentinel contract exactly: background477f survives
  * outside the envelope; real coloured band pixels overwrite it inside. */
 top=run(top,pitch,34u-height,0,1);
 top=run(top,pitch,rows[2],high_color,0);
 top=run(top,pitch,rows[1],mid_color,0);
 (void)run(top,pitch,rows[0],low_color,0);
}
