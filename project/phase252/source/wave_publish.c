/* Copy an already-rendered native frame. No waveform generation, filtering,
 * timing, allocation or palette work. Map/commit and ownership remain native.
 * Source is exactly the stock 504-pixel frame, including grid and playhead. */
#include <stdint.h>
typedef uint16_t H;typedef uint32_t U;
typedef U Pair __attribute__((__may_alias__));
int pe_wave_publish(H *dst,U pitch,U layout){
 if(layout>1u||!dst||((uintptr_t)dst&1u)||(pitch&1u)||pitch<1008u||pitch>65536u)return 0;
 U rows=layout?143u:72u,source=layout?0x0c0a6fbcu:0x0c09408cu;
 U extent=(rows-1u)*pitch+1008u;
 if((uintptr_t)dst>UINT32_MAX-extent)return 0;
 U begin=(U)(uintptr_t)dst,end=begin+extent;
 if(begin<source+rows*1008u&&end>source)return 0;
 const H *src=(const H*)(uintptr_t)source;
 for(U y=0;y<rows;y++){
  if(!((uintptr_t)dst&3u)){
   Pair *d=(Pair*)dst;const Pair*s=(const Pair*)src;
   for(U n=0;n<15u;n++){
    d[0]=s[0];d[1]=s[1];d[2]=s[2];d[3]=s[3];
    d[4]=s[4];d[5]=s[5];d[6]=s[6];d[7]=s[7];
    d[8]=s[8];d[9]=s[9];d[10]=s[10];d[11]=s[11];
    d[12]=s[12];d[13]=s[13];d[14]=s[14];d[15]=s[15];d+=16;s+=16;
   }
   d[0]=s[0];d[1]=s[1];d[2]=s[2];d[3]=s[3];
   d[4]=s[4];d[5]=s[5];d[6]=s[6];d[7]=s[7];
   d[8]=s[8];d[9]=s[9];d[10]=s[10];d[11]=s[11];
  }else{
   H*d=dst;const H*s=src;
   for(U n=0;n<63u;n++){
    d[0]=s[0];d[1]=s[1];d[2]=s[2];d[3]=s[3];
    d[4]=s[4];d[5]=s[5];d[6]=s[6];d[7]=s[7];d+=8;s+=8;
   }
  }
  dst=(H*)((uintptr_t)dst+pitch);src+=504u;
 }
 return 1;
}
