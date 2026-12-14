/* Preserve native state around the calibrated sampler filter. Only r4 is
 * intentionally replaced by neutral active=0 for owned touch sequences. */
 .section .text.pe_touch_bridge,"ax"
 .align 2
 .global pe_touch_bridge
pe_touch_bridge:
 sts.l pr,@-r15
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
 mov #0,r0
 lds r0,fpscr
 mov.l .Lfilter,r0
 jsr @r0
 nop
 tst r0,r0
 bt .Lpass
 mov #0,r0
 mov.l r0,@(32,r15)
.Lpass:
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
 lds.l @r15+,pr
 /* Exact12byte original prologue; no PC-relative instruction is displaced. */
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov r6,r9
 mov.l r10,@-r15
 mov r5,r10
 mov.l r11,@-r15
 mov.l .Lcontinue,r0
 jmp @r0
 nop
 .align 2
.Lfilter: .long pe_touch_filter
.Lcontinue: .long 0x0806133c
 .section .text.pe_close_bridge,"ax"
 .align 2
 .global pe_close_bridge
pe_close_bridge:
 sts.l pr,@-r15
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
 mov #0,r0
 lds r0,fpscr
 mov.l .Lclose_helper,r0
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
 mov.l .Lclose_original,r0
 jsr @r0
 nop
 lds.l @r15+,pr
 rts
 nop
 .align 2
.Lclose_helper: .long pe_ui_close
.Lclose_original: .long 0x08dc2740
 .section .note.GNU-stack,"",@progbits
