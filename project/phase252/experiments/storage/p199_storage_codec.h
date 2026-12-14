/* Isolated storage proposal for ARM 1.99. Not linked into firmware.
 * Native third halfword bits0..10 remain untouched; custom extension owns
 * only byte5 bits3..7 AFTER independent native-field ownership audit.
 * Base byte7 retains every original weight4 code and its original meaning.
 * Extra flags: bit0 precision, bit1 BPM decimals, bit2 phase Type3 override.
 * Type3 canonical encoding requires base flags bit0=1 (Type2 on rollback).
 */
#ifndef ASTRA_STORAGE_CODEC_H
#define ASTRA_STORAGE_CODEC_H
typedef unsigned int AstU;
#define AST_STORAGE_INVALID 0xffffffffu
#define AST_STORAGE_WORD2_MASK 0xf800u
static const unsigned char ast_storage_flags[12]={0,1,6,7,14,15,16,17,22,23,30,31};
static const unsigned char ast_storage_base[48]={
 0x0f,0x33,0x3c,0x55,0x5a,0x66,0x69,0x96,0x99,0xa5,0xaa,0xc3,
 0x17,0x1b,0x1d,0x1e,0x27,0x2b,0x2d,0x2e,0x35,0x36,0x39,0x3a,
 0x47,0x4b,0x4d,0x4e,0x53,0x56,0x59,0x5c,0x63,0x65,0x6a,0x6c,
 0x71,0x72,0x74,0x78,0x87,0x8b,0x8d,0x8e,0x93,0x95,0x9a,0x9c};
static inline AstU ast_storage_extra_encode(AstU extra){
 if(extra>7u)return AST_STORAGE_INVALID;
 if(!extra)return 0;
 AstU parity=1u^(extra&1u)^((extra>>1)&1u)^((extra>>2)&1u);
 return 0x10u|extra|(parity<<3);
}
static inline AstU ast_storage_extra_decode(AstU field){
 if(!field)return 0;
 if(field>31u||(field&0x10u)==0)return AST_STORAGE_INVALID;
 AstU extra=field&7u;
 return extra&&ast_storage_extra_encode(extra)==field?extra:AST_STORAGE_INVALID;
}
static inline AstU ast_storage_base_index(AstU code){
 for(AstU i=0;i<48u;i++)if(code==ast_storage_base[i])return i;
 return AST_STORAGE_INVALID;
}
static inline AstU ast_storage_legacy_state(AstU code){
 AstU i=ast_storage_base_index(code);
 if(i==AST_STORAGE_INVALID)return 3u; /* stable flags7/brake1x default */
 return i<12u?i:i-12u;
}
/* Returns INVALID for malformed, legacy alias+extension, or Type3 with
 * incompatible legacy phase. Caller keeps stable old-state decode but
 * disables all extensions on INVALID. No silent single-bit correction. */
static inline AstU ast_storage_decode(AstU byte7,AstU word2){
 AstU i=ast_storage_base_index(byte7);
 AstU extra=ast_storage_extra_decode((word2>>11)&31u);
 if(i==AST_STORAGE_INVALID||extra==AST_STORAGE_INVALID)return AST_STORAGE_INVALID;
 if(extra&&i>=12u&&i<24u)return AST_STORAGE_INVALID;
 if((extra&4u)&&!(ast_storage_flags[ast_storage_legacy_state(byte7)%12u]&1u))return AST_STORAGE_INVALID;
 return extra;
}
/* Validates before mutating; out-of-range preserves caller's native tuple. */
static inline AstU ast_storage_word2(AstU byte7,AstU native_word2,AstU extra){
 AstU field=ast_storage_extra_encode(extra);
 if(field==AST_STORAGE_INVALID)return AST_STORAGE_INVALID;
 AstU result=(native_word2&0x07ffu)|(field<<11);
 return ast_storage_decode(byte7,result)==extra?result:AST_STORAGE_INVALID;
}
#endif
