/* Research component: publish real hundredths with the existing native frame.
 * No graphics, I/O, allocation, timer, tempo/Sync/beatgrid writes here.
 * The presenter is not hooked until the second digit has a verified layout. */
#include <stdint.h>
#include "../storage/p199_settings.h"
typedef uint32_t U;
#define W(a) (*(volatile U*)(a))
#define F(a,t) ((t)(a))
typedef struct {U valid,source,tenths,centi;} BpmStage;
static BpmStage stage __attribute__((section(".data.p199_bpm_stage")))={0,0,0,0};
static struct {volatile U sequence,valid,tenths,centi;} frame
 __attribute__((section(".data.p199_bpm_frame")))={0,0,0,0};

void p199_bpm_stage_begin(void){
 stage.valid=0;
 if(!p199_bpm_decimals_enabled())return;
 U mode=F(0x08cf36e6u,U(*)(void))();
 U source=F(0x08d9b7b0u,U(*)(void))();
 /* Source4 rounds the base before native calculation; other display modes
  * override the tempo using unrelated values. Never advertise false digits. */
 if(mode==0u&&source!=4u){stage.source=source;stage.valid=1;}
}
void p199_bpm_stage_end(U native_tenths){
 if(!stage.valid)return;
 U mode=F(0x08cf36e6u,U(*)(void))();
 U source=F(0x08d9b7b0u,U(*)(void))();
 U base=W(0x0c0e6ad4u),product=W(0x0c0e6ad0u);
 stage.valid=0;
 if(!p199_bpm_decimals_enabled()||mode||source!=stage.source||!base||base>=65535u||
    product>1310680000u||native_tenths!=(product+50000u)/100000u)return;
 stage.tenths=native_tenths;stage.centi=(product+5000u)/10000u;stage.valid=1;
}
/* Immediately after the original384-byte copy, BEFORE native unlock. */
void p199_bpm_publish(void){
 frame.sequence++;__asm__ volatile("":::"memory");
 frame.valid=stage.valid&&p199_bpm_decimals_enabled()&&W(0x0c0e6b74u)==stage.tenths;
 frame.tenths=stage.tenths;frame.centi=stage.centi;
 stage.valid=0;
 __asm__ volatile("":::"memory");frame.sequence++;
}
/* Bounded seqlock read: never wait or retry inside graphics. Native snapshot
 * coherence still relies on the existing producer/GUI lock at the hook sites. */
U p199_bpm_read(U native_tenths,U *centi){
 if(!centi||!p199_bpm_decimals_enabled())return 0;
 U seq=frame.sequence;
 if(seq&1u)return 0;
 __asm__ volatile("":::"memory");
 U valid=frame.valid,tenths=frame.tenths,value=frame.centi;
 __asm__ volatile("":::"memory");
 if(seq!=frame.sequence||!valid||tenths!=native_tenths)return 0;
 *centi=value;return 1;
}
/* Exact decimal formatting for a future native presenter. Return0 requests
 * the original one-decimal display; do not pad unavailable precision. */
U p199_bpm_format(uint16_t *out,U capacity,U native_tenths){
 U value;if(!out||!p199_bpm_read(native_tenths,&value))return 0;
 uint16_t reverse[6];U count=0,whole=value/100u;
 do{reverse[count++]=(uint16_t)('0'+whole%10u);whole/=10u;}while(whole&&count<6u);
 if(capacity<count+4u)return 0;
 U n=0;while(count)out[n++]=reverse[--count];
 out[n++]='.';out[n++]=(uint16_t)('0'+(value/10u)%10u);out[n++]=(uint16_t)('0'+value%10u);out[n]=0;
 return n;
}
