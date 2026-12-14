/* PE02 real native Vinyl Brake duration control. Utility persistence is
 * handled by performance_settings.c in its existing byte7. K is an aligned data word
 * read once at the start of native stop; the DSP program is untouched.
 * Initial address discovery: inter55/xdj-mod-studio brake_length_apply.py,
 * MIT; see analysis/external_research/INTER55_SOURCE_PROVENANCE.json.
 * Local instructions and literal preimages are independently checked. */
#include <stdint.h>
typedef uint32_t U;typedef uint16_t H;
#define W(a) (*(volatile U*)(uintptr_t)(a))
#define R16(a) (*(volatile H*)(uintptr_t)(a))
static const U brake_k[3]={6000000u,12000000u,24000000u};
U pe_brake_get(void){
 U k=W(0x08d3714cu);
 for(U i=0;i<3u;i++)if(k==brake_k[i])return i;
 return 0xffffffffu;
}
U pe_brake_set(U choice){
 if(choice>=3u||R16(0x08d37024u)!=0xd149u||W(0x08d37148u)!=0x08e1c09cu||pe_brake_get()==0xffffffffu)return 0;
 W(0x08d3714cu)=brake_k[choice];
 return 1;
}
