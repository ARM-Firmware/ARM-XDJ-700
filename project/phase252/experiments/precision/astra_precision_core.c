/* ARM1.99 RESEARCH ONLY. No production hook or Utility setting is authorized by
 * this module. The caller supplies the ALREADY FILTERED native ADC and center;
 * the native hysteresis and packet acquisition remain outside this quantizer.
 * Physical resolution, ADC noise, mode-transition pickup and DSP audio remain
 * release blockers. Do not infer 0.01% physical steps from integer granularity.
 */
#include <stdint.h>
#define R32(a) (*(volatile uint32_t *)(a))
#define R16(a) (*(volatile uint16_t *)(a))
#define R8(a) (*(volatile uint8_t *)(a))
#define RESEARCH_ENABLE 0x50524543u
volatile uint32_t astra_precision_research_mode __attribute__((section(".data")))=0;

/* Bounded division avoids a runtime-library dependency in the isolated image.
 * Divisor is positive and <=63998; remainder remains below twice divisor. */
static uint32_t div32(uint32_t n,uint32_t d){
 uint32_t q=0,r=0;
 for(unsigned bit=32;bit;){--bit;r=(r<<1)|((n>>bit)&1u);
  if(r>=d){r-=d;q|=1u<<bit;}
 }
 return q;
}

int32_t astra_precision_map(uint32_t adc,uint32_t center,uint32_t range,int32_t fallback){
 static const uint32_t limits[4]={600,1000,1600,10000};
 if(range>=4 || center<=768 || center>=64767 || adc>65535)return fallback;
 uint32_t limit=limits[range],distance,denom;
 if(adc<center){
  distance=center-adc;denom=center-768;
  if(distance>=denom)return -(int32_t)limit;
  return -(int32_t)div32(distance*limit,denom);
 }
 distance=adc-center;denom=64767-center;
 if(distance>=denom)return (int32_t)limit;
 return (int32_t)div32(distance*limit,denom);
}

/* Test-only insertion replaces the TWO conversion-call literals belonging to
 * 08d49e68, not the globally shared native conversion. OFF tailcalls the native
 * routine with the exact original argument. ON is deliberately barred in Sync.
 * This has no user control and is not safe to publish without transition policy.
 */
uint32_t astra_precision_ratio(int32_t native_pitch){
 if(astra_precision_research_mode==RESEARCH_ENABLE && !R32(0x0b6c4010u) &&
    R8(0x0b6c4300u)!=1u){
  int32_t precise=astra_precision_map(R32(0x0b6c40a8u),R32(0x0b6c40acu),
                                    R32(0x0b6c4014u),native_pitch);
  R16(0x0b6c4088u)=(uint16_t)precise;native_pitch=precise;
 }
 return ((uint32_t(*)(int32_t))0x08d37032u)(native_pitch);
}
