/* Research hooks bound to the exact frozen ARM1.99 instruction sequences.
 * Not activated by the append-only research builder. */
 .macro helper label,argument=0
 mov.l r0,@-r15
 mov.l r1,@-r15
 mov.l r2,@-r15
 mov.l r3,@-r15
 mov.l r4,@-r15
 mov.l r5,@-r15
 mov.l r6,@-r15
 mov.l r7,@-r15
 stc.l sr,@-r15
 sts.l mach,@-r15
 sts.l macl,@-r15
 sts.l fpscr,@-r15
 sts.l fpul,@-r15
 .if \argument
 mov r0,r4
 .endif
 mov #0,r0
 lds r0,fpscr
 mov.l \label,r0
 jsr @r0
 nop
 lds.l @r15+,fpul
 lds.l @r15+,fpscr
 lds.l @r15+,macl
 lds.l @r15+,mach
 ldc.l @r15+,sr
 mov.l @r15+,r7
 mov.l @r15+,r6
 mov.l @r15+,r5
 mov.l @r15+,r4
 mov.l @r15+,r3
 mov.l @r15+,r2
 mov.l @r15+,r1
 mov.l @r15+,r0
 .endm
 .section .text.p199_bpm_produce_hook,"ax"
 .align 2
 .global p199_bpm_produce_hook
p199_bpm_produce_hook:
 sts.l pr,@-r15
 helper .Lbegin
 mov.l .Loriginal,r0
 jsr @r0
 nop
 helper .Lend,1
 lds.l @r15+,pr
 rts
 nop
 .align 2
.Lbegin: .long p199_bpm_stage_begin
.Lend: .long p199_bpm_stage_end
.Loriginal: .long p199_bpm_original

 .section .text.p199_bpm_original,"ax"
 .align 2
 .global p199_bpm_original
p199_bpm_original:
 /* Exact displaced12 bytes at08dc9348; no PC-relative instructions. */
 mov.l r13,@-r15
 mov.l r14,@-r15
 sts.l pr,@-r15
 sts.l macl,@-r15
 sts.l mach,@-r15
 add #-4,r15
 mov.l .Lcontinue,r0
 jmp @r0
 nop
 .align 2
.Lcontinue: .long 0x08dc9354

 .section .text.p199_bpm_copy_hook,"ax"
 .align 2
 .global p199_bpm_copy_hook
p199_bpm_copy_hook:
 /* Original memcpy has special r0=size,r1=dest,r2=source ABI and retains
  * r3/r4/r6. r4 is the lock token; r6 is the following unlock function. */
 mov.l r3,@-r15
 sts.l pr,@-r15
 mov.l .Lcopy,r3
 jsr @r3
 nop
 helper .Lpublish
 lds.l @r15+,pr
 mov.l @r15+,r3
 rts
 nop
 .align 2
.Lcopy: .long 0x08e1c2a8
.Lpublish: .long p199_bpm_publish
 .section .note.GNU-stack,"",@progbits
