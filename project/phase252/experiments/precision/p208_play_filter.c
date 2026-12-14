/* Precision-only play hysteresis ahead of the existing 2.04 sample wrapper.
 * At +/-6% preserve the original centre pickup and first fine increments.
 * Further out, 88 counts absorb the field-test noise. The native
 * re-acquisition threshold is 96.
 * Normal, Sync, reset, initialization and mode pickup stay on the native path.
 * Existing fader task owns these two native fields. No allocation, timer, UI,
 * storage, packet, or additional precision-state buffer is introduced. */
#include <stdint.h>
#define W(a) (*(volatile uint32_t *)(a))
#define B(a) (*(volatile uint8_t *)(a))
void p208_precision_sample(uint32_t adc,uint32_t center){
 if((W(0x091c4cb4u)&W(0x091c4cbcu)&W(0x091c4cc0u))&&
    B(0x0b6c4110u)&&W(0x0b6c4014u)<4u&&
    !W(0x0b6c4010u)&&B(0x0b6c4300u)!=1u&&B(0x0e733d4cu)!=1u&&
    center>768u&&center<64767u&&adc<=65535u){
  uint32_t held=W(0x0b6c4094u);
  int32_t delta=(int32_t)(adc-held);
  uint32_t from_center=adc<center?center-adc:adc-center;
  int32_t play=48;
  if(W(0x0b6c4014u)==0 && from_center>192u)play=from_center>384u?88:72;
  if(delta>play)held=adc-(uint32_t)play;
  else if(delta< -play)held=adc+(uint32_t)play;
  W(0x0b6c4094u)=held;W(0x0b6c40a8u)=held;
 }
 ((void(*)(uint32_t,uint32_t))0x091c3884u)(adc,center);
}
