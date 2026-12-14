/* Enter only after the original successful-map target check. Preserve native
 * machine state for fallback; success rejoins the untouched native commit. */
.little
.text
.macro save
 mov.l r0,@-r15
 mov.l r1,@-r15
 mov.l r2,@-r15
 mov.l r3,@-r15
 mov.l r4,@-r15
 mov.l r5,@-r15
 mov.l r6,@-r15
 mov.l r7,@-r15
 sts.l pr,@-r15
 stc.l sr,@-r15
 sts.l mach,@-r15
 sts.l macl,@-r15
.endm
.macro restore
 lds.l @r15+,macl
 lds.l @r15+,mach
 ldc.l @r15+,sr
 lds.l @r15+,pr
 mov.l @r15+,r7
 mov.l @r15+,r6
 mov.l @r15+,r5
 mov.l @r15+,r4
 mov.l @r15+,r3
 mov.l @r15+,r2
 mov.l @r15+,r1
 mov.l @r15+,r0
.endm
.macro bridge name,layout,commit,fallback
.align 2
.global \name
\name:
 save
 mov.l @(52,r15),r4
 mov.l @(48,r15),r5
.if \layout
 /* NORMAL entry is after the native pitch-bytes to pixel-stride conversion. */
 shll r5
.endif
 mov #\layout,r6
 mov.l 1f,r0
 jsr @r0
 nop
 tst r0,r0
 bt 2f
 restore
 mov.l 3f,r0
 jmp @r0
 nop
2:
 restore
 /* Exact twelve overwritten bytes, none PC-relative. */
.if \layout
 mov #0,r10
 mov #8,r13
 mov #4,r8
 mov #126,r12
 shll8 r13
 mov #-114,r14
.else
 mov.l @r15,r2
 mov #0,r9
 mov #8,r1
 mov #126,r11
 shlr r2
 mov.l r2,@r15
.endif
 mov.l 4f,r0
 jmp @r0
 nop
.align 2
1: .long pe_wave_publish
3: .long \commit
4: .long \fallback
.endm
bridge pe_wave_publish_performance,0,0x08dc2e38,0x08dc2dc4
bridge pe_wave_publish_normal,1,0x08dc4118,0x08dc40a0
.section .note.GNU-stack,"",@progbits
