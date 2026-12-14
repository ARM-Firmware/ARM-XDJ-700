/* SuperH entry trampolines and adapters for native variadic graphics APIs. */
    .text
    .little
    .align 2
    .global pm_rect
pm_rect:
    sts.l pr,@-r15
    mov.l r7,@-r15
    mov.l r6,@-r15
    mov.l r5,@-r15
    mov.l .Lrect,r0
    jsr @r0
    nop
    add #12,r15
    lds.l @r15+,pr
    rts
    nop
    .align 2
.Lrect: .long 0x08c2d31a

    .global pm_color
pm_color:
    sts.l pr,@-r15
    mov.l r6,@-r15
    mov.l .Lcolor,r0
    jsr @r0
    nop
    add #4,r15
    lds.l @r15+,pr
    rts
    nop
    .align 2
.Lcolor: .long 0x08c2ad4e

    .macro wrapper name,target,callback
    .align 2
    .global \name
\name:
    sts.l pr,@-r15
    sts.l mach,@-r15
    sts.l macl,@-r15
    sts.l fpscr,@-r15
    sts.l fpul,@-r15
    mov.l 1f,r0
    jsr @r0
    nop
    mov.l r0,@-r15
    mov.l 2f,r0
    jsr @r0
    nop
    mov.l @r15+,r0
    lds.l @r15+,fpul
    lds.l @r15+,fpscr
    lds.l @r15+,macl
    lds.l @r15+,mach
    lds.l @r15+,pr
    rts
    nop
    .align 2
1:  .long \target
2:  .long \callback
    .endm

    wrapper hook_meter_a, original_meter_a, phase_tick_a
    wrapper hook_meter_b, original_meter_b, phase_tick_b

    wrapper hook_collector, original_collector, phase_watchdog

    .macro trampoline name,target
    .align 2
    .global \name
\name:
    /* Stock first 12 bytes of all three selected entries. */
    mov.l r8,@-r15
    mov.l r9,@-r15
    mov.l r10,@-r15
    mov.l r11,@-r15
    mov.l r12,@-r15
    mov.l r13,@-r15
    mov.l 1f,r0
    jmp @r0
    nop
    .align 2
1:  .long \target
    .endm

    trampoline original_meter_a,0x08dc1a88
    trampoline original_meter_b,0x08dc32c0

    trampoline original_collector,0x08dc7f3c

    .section .note.GNU-stack,"",@progbits
