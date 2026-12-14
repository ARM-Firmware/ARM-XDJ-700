/* Isolated 2.0 integration of the previously verified quantizer.
 * The native fader call provides the current ADC sample and its calibration.
 * Global pitch conversion, Sync, pitch bend and MASTER TEMPO stay native.
 * No UI work, allocation, or change of the native ADC hysteresis here. */
#include <stdint.h>
extern unsigned p199_precision_enabled(void);
extern int32_t astra_precision_map(uint32_t,uint32_t,uint32_t,int32_t);
#define R32(a) (*(volatile uint32_t *)(a))
#define R16(a) (*(volatile uint16_t *)(a))
#define R8(a) (*(volatile uint8_t *)(a))
typedef struct { uint32_t valid,mode,adc,center,range;int32_t pitch; } P199PrecisionState;
extern P199PrecisionState p199_precision_state;
extern uint32_t fader_centered;

uint32_t p208_precision_ratio(int32_t native_pitch){
 uint32_t mode=R32(0x091c4cb4u);
 uint32_t adc=R32(0x0b6c40a8u),center=R32(0x0b6c40acu),range=R32(0x0b6c4014u);
 P199PrecisionState *s=&p199_precision_state;
 int32_t selected=native_pitch;
 if(R32(0x0b6c4010u)||R8(0x0b6c4300u)==1u){
  /* Native Sync/tempo reset own the result. Discard any held transition. */
  s->valid=0;
 }else{
  if(s->valid&&((mode&&R8(0x0b6c4110u))||mode!=s->mode)&&adc==s->adc&&center==s->center&&range==s->range){
   /* Preserve mode pickup. In Precision, unchanged filtered coordinates
    * must also retain pitch: a raw center-latch transition alone must not
    * toggle the speed when the filtered fader has not moved. */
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
