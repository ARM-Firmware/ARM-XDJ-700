/* ISOLATED ARM 1.99 research extension. No active firmware hooks.
 * Derived from immutable performance_settings.c SHA256 80dee32ef2ee3a043201c81815b5255bcf4c194153ce5fb20e76ff8d86a42d87.
 * Only additional storage field: third halfword F800, audited locally.
 * Hardware flash durability and power loss remain NOT TESTED. */
/* Performance Edition persistence, derived exclusively from ARM1.82.
 * Removes the preview row/value; preserves its native journal and latest-tuple
 * safety. Legacy 24 stored codes remain readable to retain existing settings;
 * brake1x commits retain the12 original flag codes; brake2x/4x use24 new
 * weight4 codes in the same byte. No new flash field. */
typedef unsigned int U;
typedef unsigned char B;
typedef unsigned short H;
#ifndef M
#define M(a) (*(volatile U *)(a))
#endif
#define MAGIC 0x50313953u
#define SETTINGS 0x080f7f0cu
#define FLAGS 0x080f7f10u
#define GENERATION 0x080f7f14u
#define CACHE ((volatile U *)0x0a4fd0f4u)
#ifndef FN
#define FN(a,t) ((t)(a))
#endif
#include "p199_settings.h"
#include "p199_storage_codec.h"
#define pe_brake_get() FN(0x091bf510u,U(*)(void))()
#define pe_brake_set(choice) FN(0x091bf548u,U(*)(U))(choice)
#define pe_ui_tick() FN(0x091befc0u,void(*)(void))()
/* Exact stable1.55 row ABI: 13 32-bit words,52bytes. */
typedef struct { U v[13]; } BnPreferenceRow;
static const B p199_pref_flags_table[12]=
 {0,1,6,7,14,15,16,17,22,23,30,31};
static const B p199_pref_code_table[24]=
 {0x0f,0x33,0x3c,0x55,0x5a,0x66,0x69,0x96,0x99,0xa5,0xaa,0xc3,
  0x17,0x1b,0x1d,0x1e,0x27,0x2b,0x2d,0x2e,0x35,0x36,0x39,0x3a};
/* New codewords use the same already-owned byte7, never another native field.
 * All codewords have weight4: every single-bit upset is rejected. Existing
 * 24 codes keep their old meaning and default brake1x. */
static const B p199_pref_brake_codes[24]={
 0x47,0x4b,0x4d,0x4e,0x53,0x56,0x59,0x5c,0x63,0x65,0x6a,0x6c,
 0x71,0x72,0x74,0x78,0x87,0x8b,0x8d,0x8e,0x93,0x95,0x9a,0x9c};
static U p199_pref_encode(U flags){
 U brake=pe_brake_get();
 if(brake>=3u)return 0;
 for(U i=0;i<12;i++)if(flags==p199_pref_flags_table[i])
  return brake?p199_pref_brake_codes[(brake-1u)*12u+i]:p199_pref_code_table[i];
 return 0;
}
static U p199_pref_decode(U byte){
 for(U i=0;i<24;i++)if(byte==p199_pref_code_table[i])return i<12u?i:i-12u;
 for(U i=0;i<24;i++)if(byte==p199_pref_brake_codes[i])return i+12u;
 return 3u; /* flags7 and brake1x */
}
U p199_preference_init(BnPreferenceRow *row);
U p199_preference_format(BnPreferenceRow *row,U *buffers);
U p199_preference_begin(BnPreferenceRow *row,U *buffers);
U p199_preference_commit(U row);
U p199_preference_version(BnPreferenceRow *row,U *buffers);
U p199_brake_init(BnPreferenceRow *row);
U p199_brake_format(BnPreferenceRow *row,U *buffers);
U p199_brake_begin(BnPreferenceRow *row,U *buffers);
U p199_brake_commit(BnPreferenceRow *row);
U p199_extra_init(BnPreferenceRow *row);
U p199_extra_format(BnPreferenceRow *row,U *buffers);
U p199_extra_begin(BnPreferenceRow *row,U *buffers);
U p199_extra_commit(BnPreferenceRow *row);
/* One aligned word is the runtime selection, restored before native UI init.
 * Bits: precision=1, BPM decimals=2, Type3=4. Journal layout is unchanged. */
static volatile U p199_extra __attribute__((section(".data.p199_extra")))=0;
static const H phase_label[]=u"PHASE METER TYPE";
static const H phase_values[3][7]={u"TYPE 1",u"TYPE 2",u"TYPE 3"};
static const H *const phase_choices[3]={phase_values[0],phase_values[1],phase_values[2]};
static const H pitch_label[]=u"PITCH MODE";
static const H pitch_values[2][10]={u"NORMAL",u"PRECISION"};
static const H *const pitch_choices[2]={pitch_values[0],pitch_values[1]};
static const H bpm_label[]=u"BPM DECIMALS";
static const H bpm_values[2][4]={u"OFF",u"ON"};
static const H *const bpm_choices[2]={bpm_values[0],bpm_values[1]};
static const H brake_label[]=u"VINYL BRAKE LENGTH";
static const H brake_values[3][3]={u"1x",u"2x",u"4x"};
static const H *const brake_choices[3]={brake_values[0],brake_values[1],brake_values[2]};
BnPreferenceRow p199_preference_table[22]
 __attribute__((section(".data.p199_preference_table")))={
 {{(U)phase_label,(U)phase_choices,3u,1u,0xffffffffu,1u,(U)p199_preference_init,(U)p199_preference_format,(U)p199_preference_begin,0x08dd1ad0u,(U)p199_preference_commit,0x08dd20a0u,0x08dd20e2u}},
 {{0x080f8c90u,0x080f8bf0u,0x00000003u,0x00000001u,0xffffffffu,0x00000001u,(U)p199_preference_init,(U)p199_preference_format,(U)p199_preference_begin,0x08dd1ad0u,(U)p199_preference_commit,0x08dd20a0u,0x08dd20e2u}},
 {{0x080f8c6cu,0x080f8becu,0x00000001u,0x00000000u,0xffffffffu,0x00000001u,(U)p199_preference_init,(U)p199_preference_format,(U)p199_preference_begin,0x08dd1ad0u,(U)p199_preference_commit,0x08dd20a0u,0x08dd20e2u}},
 {{(U)brake_label,(U)brake_choices,3u,0u,0xffffffffu,1u,(U)p199_brake_init,(U)p199_brake_format,(U)p199_brake_begin,0x08dd1ad0u,(U)p199_brake_commit,0x08dd20a0u,0x08dd20e2u}},
 {{0xa80d486cu,0x0e734e8cu,0x00000002u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd0c6eu,0x08dd198cu,0x08dd1ad0u,0x08dd1b20u,0x08dd20a4u,0x08dd20e2u}},
 {{0xa80d48a0u,0x0e734e94u,0x00000002u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd0d1eu,0x08dd198cu,0x08dd1ad0u,0x08dd1b48u,0x08dd20a0u,0x08dd20e2u}},
 {{0xa80d48b4u,0x0e734e9cu,0x00000009u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd0dceu,0x08dd198cu,0x08dd1ad0u,0x08dd1b70u,0x08dd20c6u,0x08dd20e2u}},
 {{0xa80d48d2u,0x0e734ec0u,0x00000002u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd0ee4u,0x08dd198cu,0x08dd1ad0u,0x08dd1bf4u,0x08dd20a0u,0x08dd20e2u}},
 {{0xa80d48eeu,0x0e734ec8u,0x00000002u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd0f94u,0x08dd198cu,0x08dd1ad0u,0x08dd1c1cu,0x08dd20a0u,0x08dd20e2u}},
 {{0xa80d4974u,0x0e734ef0u,0x00000012u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd1044u,0x08dd198cu,0x08dd1ad0u,0x08dd1c88u,0x08dd20a0u,0x08dd20eau}},
 {{0xa80d49a6u,0x00000000u,0x00000000u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd1124u,0x08dd199eu,0x08dd1aeeu,0x08dd1cb2u,0x08dd20a0u,0x08dd215cu}},
 {{0xa80d49c0u,0x0e734f40u,0x00000005u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd1276u,0x08dd198cu,0x08dd1ad0u,0x08dd1d0eu,0x08dd20d8u,0x08dd20e2u}},
 {{0xa80d49d6u,0x0e734f54u,0x00000006u,0xffffffffu,0xffffffffu,0x00000000u,0x08dd0c6au,0x08dd1326u,0x08dd1accu,0x08dd1b1cu,0x08dd209cu,0x08dd20deu,0x08dd21c2u}},
 {{0xa80d49eeu,0x0e734f6cu,0x00000010u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd1414u,0x08dd198cu,0x08dd1ad0u,0x08dd1e90u,0x08dd20a0u,0x08dd20e2u}},
 {{0xa80d4a20u,0x0e734fb4u,0x00000002u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd14c6u,0x08dd198cu,0x08dd1ad0u,0x08dd1ef2u,0x08dd20a0u,0x08dd20e2u}},
 {{0xa80d4a42u,0x0e734fbcu,0x00000005u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd1576u,0x08dd198cu,0x08dd1af2u,0x08dd1f6eu,0x08dd20a0u,0x08dd21a4u}},
 {{0xa80d4a60u,0x00000000u,0x00000000u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd1634u,0x08dd1aa8u,0x08dd1b1cu,0x08dd1f98u,0x08dd20deu,0x08dd2172u}},
 {{0xa80d4a94u,0x0e734fd0u,0x00000002u,0xffffffffu,0xffffffffu,0x00000001u,0x08dd0c6au,0x08dd169eu,0x08dd198cu,0x08dd1ad0u,0x08dd1fb4u,0x08dd20a0u,0x08dd20e2u}},
 {{0xa80d4aaeu,0x0e734fd8u,0x00000005u,0x00000000u,0xffffffffu,0x00000001u,0x08dd0c64u,0x08dd1774u,0x08dd198cu,0x08dd1ad0u,0x08dd1fdcu,0x08dd20a0u,0x08dd20e2u}},
 {{0x080f8334u,0x00000000u,0x00000000u,0xffffffffu,0xffffffffu,0x00000000u,0x08dd0c6au,(U)p199_preference_version,0x08dd1accu,0x08dd1b1cu,0x08dd209cu,0x08dd20deu,0x08dd21c2u}},
 {{(U)pitch_label,(U)pitch_choices,2u,0u,0xffffffffu,1u,(U)p199_extra_init,(U)p199_extra_format,(U)p199_extra_begin,0x08dd1ad0u,(U)p199_extra_commit,0x08dd20a0u,0x08dd20e2u}},
 {{(U)bpm_label,(U)bpm_choices,2u,0u,0xffffffffu,1u,(U)p199_extra_init,(U)p199_extra_format,(U)p199_extra_begin,0x08dd1ad0u,(U)p199_extra_commit,0x08dd20a0u,0x08dd20e2u}},
};
U p199_preference_count __attribute__((section(".data.p199_preference_count")))=22u;

U p199_precision_enabled(void){return M(SETTINGS)==MAGIC?(p199_extra&1u):0u;}
U p199_bpm_decimals_enabled(void){return M(SETTINGS)==MAGIC?((p199_extra>>1)&1u):0u;}
U p199_phase_type(void){
 if(M(SETTINGS)!=MAGIC)return 2u;
 return (p199_extra&4u)&&(M(FLAGS)&1u)?3u:(M(FLAGS)&1u)+1u;
}

U p199_brake_init(BnPreferenceRow *row){
 if(row!=p199_preference_table+3)return 0;
 U current=pe_brake_get();row->v[3]=current<3u?current:0u;return 0;
}
U p199_brake_format(BnPreferenceRow *row,U *buffers){
 if(row!=p199_preference_table+3)return 0;
 U current=row->v[4]<3u?row->v[4]:pe_brake_get();
 FN(0x080f8994u,U(*)(U,const H*))(buffers[0],brake_label);
 FN(0x080f8994u,U(*)(U,const H*))(buffers[1],current<3u?brake_values[current]:u"--");
 return 0;
}
U p199_brake_begin(BnPreferenceRow *row,U *buffers){
 if(row!=p199_preference_table+3)return 0;
 p199_brake_init(row);return FN(0x08dd198cu,U(*)(BnPreferenceRow*,U*))(row,buffers);
}

/* Runtime identity is read from the running image, independently of the UPD
 * filename/header. This distinguishes a stale menu or failed update from PE02. */
U p199_preference_version(BnPreferenceRow *row,U *buffers){
 static const H title[]=u"ARM PERFORMANCE";
 static const H value[]=u"PE18 MAIN 1.99 TEST";
 (void)row;
 FN(0x080f8994u,U(*)(U,const H*))(buffers[0],title);
 FN(0x080f8994u,U(*)(U,const H*))(buffers[1],value);
 return 0;
}

/* Legacy callbacks identify the four rows by exact pointer equality. Forward
 * cloned custom rows to their originals; retain original flags/BeatJump logic.
 * The generic native edit/highlight/cancel path operates on the cloned row. */
static BnPreferenceRow *p199_pref_original(BnPreferenceRow *row){
 for(U i=0;i<4;i++){
  BnPreferenceRow *original=(BnPreferenceRow *)(0x080f7f18u+i*52u);
  if(row==original)return original;
 }
 for(U i=0;i<3;i++)if(row==p199_preference_table+i)
  return (BnPreferenceRow *)(0x080f7f18u+(i<2u?i:3u)*52u);
 return 0;
}
static void p199_pref_sync_rows(void){
 for(U i=0;i<3;i++)p199_preference_table[i].v[3]=
  ((BnPreferenceRow *)0x080f7f18u)[i<2u?i:3u].v[3];
 p199_preference_table[0].v[3]=p199_phase_type()-1u;
}
U p199_preference_init(BnPreferenceRow *row){
 {
  BnPreferenceRow *original=p199_pref_original(row);
  if(original){FN(0x080f8a60u,U(*)(BnPreferenceRow *))(original);row->v[3]=original->v[3];}
  if(row==p199_preference_table)row->v[3]=p199_phase_type()-1u;
 }
 return 0;
}
U p199_preference_begin(BnPreferenceRow *row,U *buffers){
 p199_preference_init(row);
 return FN(0x08dd198cu,U(*)(BnPreferenceRow *,U *))(row,buffers);
}
U p199_preference_format(BnPreferenceRow *row,U *buffers){
 if(row==p199_preference_table){
  U current=row->v[4]<3u?row->v[4]:p199_phase_type()-1u;
  FN(0x080f8994u,U(*)(U,const H*))(buffers[0],phase_label);
  FN(0x080f8994u,U(*)(U,const H*))(buffers[1],current<3u?phase_values[current]:u"--");
  return 0;
 }
 {
  BnPreferenceRow *original=p199_pref_original(row);
  if(original){
   U pending=original->v[4];original->v[4]=row->v[4];
   FN(0x080f8b90u,U(*)(BnPreferenceRow *,U *))(original,buffers);
   original->v[4]=pending;
  }
 }
 return 0;
}


static volatile struct {
    U ready, resetting, sequence, pending, busy, last_attempt;
} p199_pref_state __attribute__((section(".data.p199_pref_state")))={0,0,0,0,0,0};

static void p199_pref_normalize(void)
{
    U fpscr;
    __asm__ volatile("sts fpscr,%0":"=r"(fpscr));
    fpscr&=0xffe7ffffu;
    __asm__ volatile("lds %0,fpscr"::"r"(fpscr));
}
static U p199_pref_lock(void){p199_pref_normalize();return FN(0x08dfd1acu,U(*)(void))();}
static void p199_pref_unlock(U token){FN(0x08dfd1b8u,void(*)(U))(token);}
static U p199_pref_clock(void){p199_pref_normalize();return FN(0x08cfbf5cu,U(*)(void))();}
static U p199_pref_current_code(void)
{
    return M(SETTINGS)==MAGIC?
        p199_pref_encode(M(FLAGS))|(p199_extra<<8):0;
}

/* Called under the preference lock. Keep native bits and legacy byte7 intact. */
static void p199_pref_cache_code(U code)
{
    U word=ast_storage_word2(code&255u,CACHE[3],code>>8);
    if(word==AST_STORAGE_INVALID)return;
    CACHE[3]=word;
    CACHE[4]=(CACHE[4]&255u)|((code&255u)<<8);
}

/* One POL attempt. Reentrant producers update the same native cache and
 * sequence; an in-progress attempt never clears a newer pending tuple. */
static void p199_pref_drain(void)
{
    U words[4], sequence, accepted=0, pool, token=p199_pref_lock();
    U *msg=0;
    if(!p199_pref_state.ready||p199_pref_state.resetting||!p199_pref_state.pending||p199_pref_state.busy){p199_pref_unlock(token);return;}
    p199_pref_state.busy=1;
    sequence=p199_pref_state.sequence;
    for(U i=0;i<4;i++)words[i]=CACHE[i+1]&65535u;
    p199_pref_unlock(token);
    p199_pref_state.last_attempt=p199_pref_clock();
    pool=M(0x0a4fd33cu);
    p199_pref_normalize();
    if(FN(0x08e02ff8u,U(*)(U,U**,U))(pool,&msg,0)==0&&msg){
        for(U i=0;i<35;i++)msg[i]=0;
        msg[1]=2;
        for(U i=0;i<4;i++)msg[i+2]=words[i];
        p199_pref_normalize();
        if(FN(0x08e0136cu,U(*)(U,U*))(M(0x0a4fd338u),msg)==0)accepted=1;
        else {p199_pref_normalize();FN(0x08e03130u,void(*)(U,U*))(pool,msg);}
    }
    token=p199_pref_lock();
    if(accepted&&p199_pref_state.sequence==sequence)p199_pref_state.pending=0;
    p199_pref_state.busy=0;
    p199_pref_unlock(token);
}

/* Only confirmed changes request custom persistence. The original callback
 * retains every flag/generation/Beat Jump side effect. */
static void p199_pref_changed(U before)
{
    U token=p199_pref_lock(),code=p199_pref_current_code();
    if(p199_pref_state.ready&&!p199_pref_state.resetting&&code!=before&&code){
        p199_pref_cache_code(code);
        p199_pref_state.sequence++;
        p199_pref_state.pending=1;
    }
    p199_pref_unlock(token);
    p199_pref_drain();
}

U p199_preference_commit(U address)
{
    BnPreferenceRow *row=(BnPreferenceRow *)address;
    BnPreferenceRow *original=p199_pref_original(row);
    U before=p199_pref_current_code();
    if(row==p199_preference_table){
        U choice=row->v[4];
        if(choice>=3u||M(SETTINGS)!=MAGIC||p199_pref_state.resetting)return 0;
        U token=p199_pref_lock();
        U flags=(M(FLAGS)&~1u)|(choice?1u:0u);
        U extra=(p199_extra&~4u)|(choice==2u?4u:0u);
        if(flags!=M(FLAGS)||extra!=p199_extra){
            M(FLAGS)=flags;p199_extra=extra;M(GENERATION)++;
        }
        p199_pref_unlock(token);
        p199_pref_sync_rows();
        if(p199_pref_current_code()!=before)p199_pref_changed(before);
        return 0;
    }
    if(original){
        U pending=original->v[4];
        original->v[4]=row->v[4];
        FN(0x080f8ab0u,U(*)(U))((U)original);
        original->v[4]=pending;
        p199_pref_sync_rows();
    }
    if(p199_pref_current_code()!=before)p199_pref_changed(before);
    return 0; /* Suppress duplicate native serializer, as integrated 1.55. */
}

static U p199_extra_mask(BnPreferenceRow *row){
    return row==p199_preference_table+20?1u:row==p199_preference_table+21?2u:0u;
}
U p199_extra_init(BnPreferenceRow *row){
    U mask=p199_extra_mask(row);
    if(mask)row->v[3]=(p199_extra&mask)?1u:0u;
    return 0;
}
U p199_extra_format(BnPreferenceRow *row,U *buffers){
    U mask=p199_extra_mask(row);
    if(!mask)return 0;
    U choice=row->v[4]<2u?row->v[4]:((p199_extra&mask)?1u:0u);
    FN(0x080f8994u,U(*)(U,const H*))(buffers[0],mask==1u?pitch_label:bpm_label);
    FN(0x080f8994u,U(*)(U,const H*))(buffers[1],mask==1u?pitch_values[choice]:bpm_values[choice]);
    return 0;
}
U p199_extra_begin(BnPreferenceRow *row,U *buffers){
    if(!p199_extra_mask(row))return 0;
    p199_extra_init(row);
    return FN(0x08dd198cu,U(*)(BnPreferenceRow*,U*))(row,buffers);
}
U p199_extra_commit(BnPreferenceRow *row){
    U mask=p199_extra_mask(row);
    if(!mask||row->v[4]>=2u||M(SETTINGS)!=MAGIC||p199_pref_state.resetting)return 0;
    U token=p199_pref_lock(),before=p199_pref_current_code();
    U extra=(p199_extra&~mask)|(row->v[4]?mask:0u);
    if(extra!=p199_extra){p199_extra=extra;M(GENERATION)++;}
    p199_pref_unlock(token);
    p199_extra_init(row);
    if(p199_pref_current_code()!=before)p199_pref_changed(before);
    return 0;
}

void p199_pref_performance_mode(U mode)
{
    if(mode>1u||M(SETTINGS)!=MAGIC||((M(FLAGS)>>4)&1u)==mode)return;
    /* The inherited row remains private for its tested commit logic. It is
     * absent from every public Utility list: selection belongs on Performance. */
    BnPreferenceRow *row=(BnPreferenceRow *)(0x080f7f18u+2u*52u);
    U pending=row->v[4];row->v[4]=mode;
    p199_preference_commit((U)row);row->v[4]=pending;
}

U p199_brake_commit(BnPreferenceRow *row){
 if(row!=p199_preference_table+3||M(SETTINGS)!=MAGIC||row->v[4]>=3u||p199_pref_state.resetting)return 0;
 U before=p199_pref_current_code();
 if(pe_brake_set(row->v[4])){
  p199_brake_init(row);
  if(p199_pref_current_code()!=before)p199_pref_changed(before);
 }
 return 0;
}

void p199_pref_observe_tap(void)
{
    U before_magic=M(SETTINGS),before_flags=M(FLAGS);
    FN(0x080614dcu,void(*)(void))();
    /* The common idle path needs no codec lookup. Preserve the exact encoded
     * before/after comparison for actual flag, validity or preference changes. */
    if(M(SETTINGS)!=before_magic||M(FLAGS)!=before_flags){
        U before=before_magic==MAGIC?
            p199_pref_encode(before_flags)|(p199_extra<<8):0;
        if(!(M(FLAGS)&1u))p199_extra&=~4u;
        if(p199_pref_current_code()!=before)p199_pref_changed(before);
    }
    pe_ui_tick(); /* Existing GUI collector; no new background activity. */
    if(p199_pref_state.ready&&p199_pref_state.pending&&!p199_pref_state.resetting){
        U now=p199_pref_clock();
        if(now-p199_pref_state.last_attempt>=250u)p199_pref_drain();
    }
}

/* Both original native Utility producer call sites use this boundary.
 * Preserve all four original low/native values and replace only byte7.
 * Before boot activation/during reset the exact original producer is used. */
void p199_pref_native_write(U a,U b,U c,U d)
{
    U token=p199_pref_lock(),code=p199_pref_current_code();
    if(!p199_pref_state.ready||p199_pref_state.resetting||!code){
        p199_pref_unlock(token);p199_pref_normalize();
        FN(0x08c5de4au,void(*)(U,U,U,U))(a,b,c,d);return;
    }
    CACHE[1]=a&65535u;CACHE[2]=b&65535u;CACHE[3]=c&65535u;
    CACHE[4]=d&255u;p199_pref_cache_code(code);
    p199_pref_state.sequence++;p199_pref_state.pending=1;
    p199_pref_unlock(token);
    p199_pref_drain();
}

/* Only Backup_TASK's TYPE2 writer literal is hooked. The queue is an
 * invalidation/request for latest preferences, never an old native snapshot.
 * This prevents retry/reentrancy/pre-reset messages restoring stale values.
 * During synchronous native reset TYPE2 is deferred; the original direct
 * reset/default writer is untouched. Other Backup message types are untouched. */
U p199_pref_consume(U a,U b,U c,U d)
{
    U token=p199_pref_lock(),code=p199_pref_current_code();
    if(p199_pref_state.resetting){
        p199_pref_state.sequence++;p199_pref_state.pending=1;p199_pref_unlock(token);return 0;
    }
    if(p199_pref_state.ready&&code){
        a=CACHE[1]&65535u;b=CACHE[2]&65535u;c=CACHE[3]&65535u;
        d=(CACHE[4]&255u)|((code&255u)<<8);
    }
    p199_pref_unlock(token);p199_pref_normalize();
    return FN(0x08c5bff4u,U(*)(U,U,U,U))(a,b,c,d);
}

/* Called only after native Backup init or a synchronous native reset. */
static void p199_pref_reload(void)
{
    H words[4];U flags,state;
    p199_pref_normalize();
    FN(0x08c5de08u,void(*)(H*,H*,H*,H*))(&words[0],&words[1],&words[2],&words[3]);
    state=p199_pref_decode(words[3]>>8);
    flags=p199_pref_flags_table[state%12u];
    U extra=ast_storage_decode(words[3]>>8,words[2]);
    p199_extra=extra==AST_STORAGE_INVALID?0u:extra;
    if(M(SETTINGS)==MAGIC)pe_brake_set(state/12u);
    if(M(SETTINGS)==MAGIC&&M(FLAGS)!=flags){M(FLAGS)=flags;M(GENERATION)++;}
}

void p199_pref_boot_before(void)
{
    p199_pref_state.ready=0;p199_pref_state.resetting=0;p199_pref_state.pending=0;
    p199_pref_state.busy=0;p199_pref_state.last_attempt=0;p199_pref_state.sequence++;
    p199_pref_reload(); /* Before the original preference/UI initializer reads flags. */
}
void p199_pref_boot_after(void){
    /* Defend against a late reset of brake K during native Utility init.
     * Such a reset has not been observed in the native simulation; the
     * hardware power-cycle failure remains to be diagnosed. Replay only
     * the saved brake value
     * after native init; do not change flags or create a write request here. */
    H words[4];
    p199_pref_normalize();
    FN(0x08c5de08u,void(*)(H*,H*,H*,H*))(&words[0],&words[1],&words[2],&words[3]);
    U saved=p199_pref_decode(words[3]>>8);
    if(M(SETTINGS)==MAGIC)(void)pe_brake_set(saved/12u);
    p199_pref_state.ready=1;
}

void p199_pref_reset_before(void)
{
    U token=p199_pref_lock();
    p199_pref_state.ready=0;p199_pref_state.resetting=1;
    p199_pref_state.sequence++;p199_pref_state.pending=0;
    p199_pref_unlock(token);
}
void p199_pref_reset_after(void)
{
    U token,code;
    p199_pref_reload(); /* Native preset byte00 -> original custom defaults7. */
    token=p199_pref_lock();
    p199_pref_state.resetting=0;p199_pref_state.ready=1;
    code=p199_pref_current_code();
    if(code)p199_pref_cache_code(code);
    p199_pref_state.sequence++;
    /* Preserve the reset's final native tuple, even if its queued update was
     * deferred while the native reset touched the journal synchronously. */
    p199_pref_state.pending=1;
    p199_pref_unlock(token);
    p199_pref_drain();
}
