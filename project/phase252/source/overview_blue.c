/* Small BLUE overview only. Native sampling, gain, heights, shade selection,
 * horizontal duplication, markers and commit remain native. The large wave,
 * RGB and 3-Band do not use this code. No I/O, allocation, RTOS or FPU calls.
 * Preserve the native column overwrite after its loop/region prepass too.
 * A vertical luminance ramp makes the existing silhouette easier to read;
 * it does not add spectral/audio samples or claim additional resolution. */
#include <stdint.h>
typedef uint16_t H;
typedef uint32_t U;
static struct { H original[13],rows[13][34]; U valid; }
 cache __attribute__((section(".data.pe_blue")))={0};

void pe_blue_column(H *top,U pitch,U shade,U height){
 if(!top||(pitch&1u)||pitch<1000u||pitch>65536u||shade>12u||!height||height>34u)return;
 if((uintptr_t)top>UINT32_MAX-33u*pitch)return;
 H color=((volatile H *)(uintptr_t)0x0e7355e0u)[shade];
 H *ramp=cache.rows[shade];
 if(!(cache.valid&(1u<<shade))||cache.original[shade]!=color){
  /* Native RGB565 channels, rounded independently. Bottom keeps the exact
   * native colour; upper pixels are darker, as in the supplied Blue example.
   * Cache only 13 colour ramps (884 bytes), never track/audio data. */
  for(U y=0;y<34u;y++){
   U gain=32u-(y*20u+16u)/33u;
   U r=(((U)color>>11)*gain+16u)>>5;
   U g=((((U)color>>5)&63u)*gain+16u)>>5;
   U b=(((U)color&31u)*gain+16u)>>5;
   ramp[y]=(H)((r<<11)|(g<<5)|b);
  }
  cache.original[shade]=color;cache.valid|=1u<<shade;
 }
 /* Draw bottom-up with pointer increments; no per-row multiply, palette
  * adapter or division. The native prepass can fill pixels above the wave;
  * overwrite that region with zero exactly as the old column did. */
 H *p=(H *)((uintptr_t)top+33u*pitch);
 for(U y=0;y<height;y++){
  *p=ramp[y];p=(H *)((uintptr_t)p-pitch);
 }
 for(U y=height;y<34u;y++){
  *p=0;p=(H *)((uintptr_t)p-pitch);
 }
}
