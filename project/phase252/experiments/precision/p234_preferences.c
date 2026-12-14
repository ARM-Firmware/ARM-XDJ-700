#include <stdint.h>

/* Earlier Type 3 journals used the same eighteen preference combinations
 * as Type 2, with separate on-disk codes. Read both encodings. Future
 * saves use the existing two-mode writer. */
unsigned p234_decode(unsigned code){
    static const uint8_t legacy_stacked[] = {
        0xa3,0xa6,0xa9,0xac,0xb1,0xb2,0xb4,0xb8,0xc5,
        0xc6,0xc9,0xca,0xcc,0xd1,0xd2,0xd4,0xd8,0xe1
    };
    for(unsigned i=0;i<sizeof legacy_stacked;i++){
        if(code==legacy_stacked[i])return 2*i+1;
    }
    return ((unsigned (*)(unsigned))0x091bd85cu)(code);
}
