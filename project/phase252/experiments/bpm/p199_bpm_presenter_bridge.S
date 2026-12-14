/* Two reviewed prospective literal hooks, not installed by research build:
 *08dbd0f0:08db8864 -> p199_bpm_present_hook (GUI update)
 *080b6ea0:08d255d2 -> p199_bpm_image_hook (native image renderer vtable).
 * The second hook's non-target path restores entry SR/r0/r1 and tail-calls
 * the original renderer; no preference lookup, allocation or extra draw. */
 .section .text.p199_bpm_present_hook,"ax"
 .align 2
 .global p199_bpm_present_hook
p199_bpm_present_hook:
 sts.l pr,@-r15
 mov.l .Lupdate,r0
 jsr @r0
 nop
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
 mov.l .Lpresent,r0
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
 lds.l @r15+,pr
 rts
 nop
 .align 2
.Lupdate: .long 0x08db8864
.Lpresent: .long p199_bpm_present

 .section .text.p199_bpm_image_hook,"ax"
 .align 2
 .global p199_bpm_image_hook
p199_bpm_image_hook:
 mov.l r0,@-r15
 mov.l r1,@-r15
 stc sr,r1
 mov.l .Ltarget,r0
 mov.l @r0,r0
 cmp/eq r0,r5
 bt .Lfraction
 ldc r1,sr
 mov.l @r15+,r1
 mov.l @r15+,r0
 /* Original doesn't consume incoming r0; use r0 for its absolute branch. */
 mov.l .Ldraw,r0
 jmp @r0
 nop
.Lfraction:
 ldc r1,sr
 mov.l @r15+,r1
 mov.l @r15+,r0
 mov.l .Ldraw_fraction,r0
 jmp @r0
 nop
 .align 2
.Ltarget: .long p199_bpm_fraction_target
.Ldraw: .long 0x08d255d2
.Ldraw_fraction: .long p199_bpm_image_draw
 .section .note.GNU-stack,"",@progbits
