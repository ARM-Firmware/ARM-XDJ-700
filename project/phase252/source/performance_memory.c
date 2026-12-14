#include "performance_memory.h"
#include <stdint.h>
typedef uint32_t pe_memory_word __attribute__((__may_alias__));
/* All current explicit callers copy distinct private aggregate objects or
 * clear their owned native pool block. Volatile prevents libc-recognition
 * recursion and preserves each actual RAM access in this freestanding build. */
void *pe_memory_copy(void *destination,const void *source,size_t bytes){
 volatile unsigned char *to=destination;const volatile unsigned char *from=source;
 if(!(((uintptr_t)to|(uintptr_t)from)&3u)){
  volatile pe_memory_word *words=(volatile pe_memory_word*)to;
  const volatile pe_memory_word *input=(const volatile pe_memory_word*)from;
  while(bytes>=4u){*words++=*input++;bytes-=4u;}
  to=(volatile unsigned char*)words;from=(const volatile unsigned char*)input;
 }
 while(bytes--)*to++=*from++;
 return destination;
}
void pe_memory_zero(void *destination,size_t bytes){
 volatile unsigned char *to=destination;
 if(!((uintptr_t)to&3u)){
  volatile pe_memory_word *words=(volatile pe_memory_word*)to;
  while(bytes>=4u){*words++=0;bytes-=4u;}
  to=(volatile unsigned char*)words;
 }
 while(bytes--)*to++=0;
}
/* Compiler-generated aggregate copies share the same bounded implementation. */
void *memcpy(void *destination,const void *source,size_t bytes){
 return pe_memory_copy(destination,source,bytes);
}
void *memset(void *destination,int value,size_t bytes){
 if(!value)pe_memory_zero(destination,bytes);
 else {volatile unsigned char *to=destination;while(bytes--)*to++=(unsigned char)value;}
 return destination;
}
