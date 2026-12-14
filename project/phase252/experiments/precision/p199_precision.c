/* Isolated 2.0 integration of the previously verified quantizer.
 * The native fader call provides the current ADC sample and its calibration.
 * Global pitch conversion, Sync, pitch bend and MASTER TEMPO stay native.
 * No UI work, allocation, or change of the native ADC hysteresis here. */
#include <stdint.h>
#include "../storage/p199_settings.h"
extern int32_t astra_precision_map(uint32_t,uint32_t,uint32_t,int32_t);
#define R32(a) (*(volatile uint32_t *)(a))
#define R16(a) (*(volatile uint16_t *)(a))
#define R8(a) (*(volatile uint8_t *)(a))
typedef struct { uint32_t valid,mode,adc,center,range;int32_t pitch; } P199PrecisionState;
P199PrecisionState p199_precision_state __attribute__((section(".data.p199_precision_state")))={0,0,0,0,0,0};
static uint32_t fader_centered __attribute__((section(".data.p204_fader_centered")))=0;

void p204_fader_sample(uint32_t adc, uint32_t center)
{
    /* The native fader uses 96 ADC counts of hysteresis and a 48-count
     * bias. Use the unshifted input pair for a narrower center detent. */
    uint32_t distance = adc < center ? center - adc : adc - center;
    fader_centered = center > 768u && center < 64767u && adc <= 65535u &&
                     distance <= (fader_centered ? 96u : 48u);
    ((void (*)(uint32_t, uint32_t))0x08d49e68u)(adc, center);
}

uint32_t p199_precision_ratio(int32_t native_pitch){
 uint32_t mode=p199_precision_enabled();
 uint32_t adc=R32(0x0b6c40a8u),center=R32(0x0b6c40acu),range=R32(0x0b6c4014u);
 P199PrecisionState *s=&p199_precision_state;
 int32_t selected=native_pitch;
 if(R32(0x0b6c4010u)||R8(0x0b6c4300u)==1u){
  /* Native Sync/tempo reset own the result. Discard any held transition. */
  s->valid=0;
 }else{
  if(s->valid&&mode!=s->mode&&adc==s->adc&&center==s->center&&range==s->range){
   /* The native routine may run repeatedly with the same filtered ADC.
    * Confirming a menu choice must not change applied speed at rest. */
   selected=s->pitch;
  }else{
   if(mode)selected=fader_centered?0:astra_precision_map(adc,center,range,native_pitch);
   s->mode=mode;
  }
  s->valid=1;s->adc=adc;s->center=center;s->range=range;s->pitch=selected;
 }
 if(selected!=native_pitch)R16(0x0b6c4088u)=(uint16_t)selected;
 return ((uint32_t(*)(int32_t))0x08d37032u)(selected);
}
