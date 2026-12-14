/* ARM 2.45. Only the calibrated +/-6% manual fader. Preserve 2.44
 * on all other paths. No new state, timers, menu or drawing. */
#include <stdint.h>
typedef uint32_t U;
#define W(x) (*(volatile U*)(x))
#define B(x) (*(volatile uint8_t*)(x))
#define H(x) (*(volatile uint16_t*)(x))
#define F(x,t) ((t)(x))
#define ADC W(0x0b6c40a8u)
#define CENTER W(0x0b6c40acu)
#define PITCH H(0x0b6c4088u)
#define RATE W(0x0b6c408cu)
#define APPLIED W(0x0b6c2c50u)
#define MODE W(0x091c4cb4u)
#define PREC ((volatile struct saved*)0x091c4cbcu)
struct saved {U valid,mode,adc,center,range;int pitch;};
static U manual(void){
 return !W(0x0b6c4014)&&!W(0x0b6c4010)&&B(0x0b6c4300)!=1u&&!B(0x0b6c4023);
}
static U divide(U a,U b){
 U bit=1,q=0;
 while(b<=a/2u){bit*=2;b*=2;}
 for(;bit;b>>=1,bit>>=1)if(a>=b){a-=b;q+=bit;}
 return q;
}
static U native(int pitch){return F(0x08d37032,U(*)(int))(pitch);}
static U close_rate(U a,U b){return a-b+54u<=108u;}
/* k is the closest representable fader step to an integer BPM.
 * Broaden its catchment without flattening any other pitch step.
 * Piecewise-linear shoulders taper to the original bins in 6 steps. */
static int broaden(int pitch,int k,U adc,U center){
 U n=k<0?-k:k;
 if(n<11||n>593||center<=768||center>=64767||adc>65535)return pitch;
 U width=k<0?center-768:64767-center;
 U dist=k<0?center-adc:adc-center;
 if(dist>=width)return pitch;
 int dx=(int)(dist*600)-(int)(width*n);
 int d=(int)width;
 if(dx< -6*d||dx>=7*d)return pitch;
 int p=0;
 if(dx< -2*d)p=-1-(int)divide((U)(-2*d-dx-1)*3,2*width);
 if(dx>=3*d)p=1+(int)divide((U)(dx-3*d)*3,2*width);
 return k<0?k-p:k+p;
}
U fine245(int input){
 volatile struct saved *s=PREC;
 U old=RATE,adc=ADC,center=CENTER;
 int oldp=s->pitch;
 U ready=s->valid&&s->range==0&&center==s->center;
 U held=ready&&s->adc==adc&&((MODE&&B(0x0b6c4110u))||MODE!=s->mode);
 U ratio=F(0x091ca950,U(*)(int))(input);
 if(!manual()||!s->valid)return ratio;
 int p=s->pitch;
 if(held&&oldp==p&&close_rate(old,ratio))return old;
 U bpm=H(0x09d24690);
 if(!MODE||!B(0x0b6c4110u)||bpm<10000||bpm>20000||!p||p<=-600||p>=600)return ratio;
 U product=bpm*(10000+p),goal=(product+500000u)/1000000u;
 int gap=(int)(goal*1000000u-product);
 if(gap>170000||gap< -170000)return ratio;
 int diff=(int)(goal*100u)-(int)bpm;
 U mag=(U)(diff<0?-diff:diff);
 int k=(int)divide(mag*10000u+bpm/2,bpm);
 if(diff<0)k=-k;
 int chosen=broaden(p,k,adc,center);
 if(chosen!=p){s->pitch=chosen;PITCH=(uint16_t)chosen;ratio=native(chosen);}
 if(chosen==k){
  /* Nearest Q20 speed to the real integer, not a cosmetic rounding.
   * For 100..200 BPM the numerator is split to fit unsigned 32 bits. */
  U q=divide((mag<<20)+bpm/2,bpm);
  U precise=diff<0?1048576u-q:1048576u+q;
  if(close_rate(precise,ratio))ratio=precise;
 }
 /* An unchanged step must not retune a playing track as metadata changes. */
 if(ready&&oldp==chosen&&close_rate(old,chosen==k?native(chosen):ratio))return old;
 return ratio;
}
/* This call site is exclusive to the native, nonzero manual rate path.
 * Keep Sync/reset/special play modes in charge. Never replace a jog target. */
U apply245(void){
 U mode=F(0x08cf36e6,U(*)(void))();
 if(!mode&&manual()&&PREC->valid&&PREC->mode&&
    H(0x0b6c2c54)==PITCH&&PREC->pitch==(int16_t)PITCH){
  U rate=RATE;
  if(close_rate(rate,APPLIED))APPLIED=rate;
 }
 return mode;
}
/* Stage the rounded BPM from the actual descriptor only when the native
 * BPM product, pitch and active manual rate all describe the same frame. */
void digits245(U tenths){
 F(0x091c39ec,void(*)(U))(tenths);
 if(!W(0x091c4ce4)||!manual()||!PREC->valid||!PREC->mode)return;
 U base=W(0x0c0e6ad4),rate=RATE;
 int p=(int16_t)PITCH;
 if(base<10000||base>20000||base!=H(0x09d24690)||!p||APPLIED!=rate||
    p!=PREC->pitch||W(0x0c0e6ad0)!=base*(10000+p))return;
 U original=native(p);
 if(rate!=original&&close_rate(rate,original))
  W(0x091c4cf0)=(U)(((uint64_t)base*rate+524288u)>>20);
}
