/* Publish CPU-written waveform pixels before the original graphics unmap.
 * Only three existing waveform commit callsites use this wrapper. No drawing,
 * palette, framebuffer swap, global unmap hook, allocation, timer or IRQ work.
 * The full CPU-written allocation is still mapped and privately held by its
 * native painter. Never write back a final LCD framebuffer after 2DG rendering.
 */
#include <stdint.h>
typedef uint32_t U;
#define W(a) (*(volatile const U *)(uintptr_t)(a))
#define POOL_BEGIN 0x09d52b00u
#define POOL_END   0x0a0fc400u
extern void pe_wave_device_order(void);

static int ram(U p,U bytes){
 U area=p&0xe0000000u,physical=p&0x1fffffffu;
 return (area==0 || area==0x80000000u || area==0xa0000000u) &&
        !(p&3u) && physical>=0x08000000u && physical<=0x10000000u-bytes;
}
U pe_wave_commit(U h){
 U width,height,geometry,back,meta,pixels,bytes,capacity;
 if(h<0x09d35764u || h>=0x09d39764u || ((h-0x09d35764u)&63u))goto native;
 if(h==W(0x0e736160u)){width=504u;height=143u;}
 else if(h==W(0x0e735fb8u)){width=504u;height=72u;}
 else if(h==W(0x0e735620u)){width=500u;height=34u;}
 else goto native;
 geometry=width|(height<<16);
 if(W(h)!=geometry || (W(h+24u)&0x41000000u)!=0x41000000u)goto native;
 back=W(h+28u);
 if(!ram(back,156u) || !(W(back)&0x40000000u) ||
    W(back+8u)!=geometry || W(back+28u)!=0x0a4c78e4u)goto native;
 meta=W(back+152u);
 if(!ram(meta,20u) || W(meta+4u)!=width || W(meta+8u)!=height)goto native;
 pixels=W(meta+12u);capacity=W(meta+16u);bytes=width*height*2u;
 /* Allocator: aligned256, tightly packed RGB565, rounded256 capacity.
  * Last cacheline padding belongs to this allocation. No neighboring pixels,
  * P2 aliases, unknown pools or scanout buffers are purged. */
 if((pixels&255u) || pixels<POOL_BEGIN || pixels>=POOL_END ||
    capacity!=((bytes+255u)&~255u) || capacity>POOL_END-pixels)goto native;
 ((void(*)(U,U))0x08b3bdb0u)(pixels,bytes);
 pe_wave_device_order();
native:
 /* Exactly one original unmap even for invalid/unknown/already unmapped data.
  * Preserve native return codes and error handling, with no new waiting loop. */
 return ((U(*)(U))0x08c2c984u)(h);
}
