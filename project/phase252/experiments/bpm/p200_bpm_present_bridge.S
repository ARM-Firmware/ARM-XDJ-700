/* GUI update: call the original, then publish the draw plan without
 * perturbing the original update's returned machine state.
 */
 .section .text.p200_bpm_present_hook,"ax"
 .align 2
 .global p200_bpm_present_hook
p200_bpm_present_hook:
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
.Lpresent: .long p200_bpm_update

/* Global native image dispatch. On OFF or invalid geometry, the seven
 * instructions before the native entry do no stack or preference access.
 * Only r0/r1/T change. Native 08d255d2 writes each before its first read.
 */
 .section .text.p200_bpm_image_hook,"ax"
 .align 2
 .global p200_bpm_image_hook
p200_bpm_image_hook:
 mov.l .Lwidgets,r0
 mov.l @r0,r1
 tst r1,r1
 bt .Lnative
 cmp/eq r1,r5
 bt .Lslot0
 mov.l @(4,r0),r1
 cmp/eq r1,r5
 bt .Lslot1
 mov.l @(8,r0),r1
 cmp/eq r1,r5
 bt .Lslot2
 mov.l @(12,r0),r1
 cmp/eq r1,r5
 bt .Lslot3
.Lnative:
 mov.l .Loriginal_draw,r0
 jmp @r0
 nop
.Lslot0:
 bra .Lcustom
 mov #0,r6
.Lslot1:
 bra .Lcustom
 mov #1,r6
.Lslot2:
 bra .Lcustom
 mov #2,r6
.Lslot3:
 mov #3,r6
.Lcustom:
 mov.l .Lcustom_draw,r0
 jmp @r0
 nop
 .align 2
.Lwidgets: .long p200_bpm_widgets
.Loriginal_draw: .long 0x08d255d2
.Lcustom_draw: .long p200_bpm_draw

/* In the native bitmap renderer r12 is the current bitmap widget. */
 .section .text.p202_bpm_resolve_image,"ax"
 .align 2
 .global p202_bpm_resolve_image
p202_bpm_resolve_image:
 mov.l .Lowner,r0
 mov.l @r0,r0
 cmp/eq r12,r0
 bf .Lstock_image
 tst r0,r0
 bt .Lstock_image
 mov.l .Lsprite,r0
 rts
 nop
.Lstock_image:
 mov.l .Lstock_resolver,r0
 jmp @r0
 nop
 .align 2
.Lowner: .long p202_bpm_sprite_owner
.Lsprite: .long p202_bpm_sprite
.Lstock_resolver: .long 0x08b29708
 .section .note.GNU-stack,"",@progbits
