/* Function-entry hooks. No native mid-function instruction is replaced.
 * Before helpers preserve the incoming machine state. After helpers preserve
 * the state actually returned by the original routine, including its r0.
 * Helper C uses integer-only SH4 code and preserves r8..r14 by the ABI.
 * FPSCR is normalized only while a helper runs; no IRQ lock spans the call.
 */
#ifndef IP_BOOT_ORIGINAL
#define IP_BOOT_ORIGINAL 0x08cf321c
#endif
#ifndef IP_RESET_ORIGINAL
#define IP_RESET_ORIGINAL 0x08d6a128
#endif

    .macro p199_pref_helper target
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
    mov.l \target,r0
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

    .section .text.p199_pref_boot_hook,"ax"
    .align 2
    .global p199_pref_boot_hook
    .type p199_pref_boot_hook,@function
p199_pref_boot_hook:
    sts.l pr,@-r15
    p199_pref_helper .Lboot_before
    mov.l .Lboot_original,r0
    jsr @r0
    nop
    p199_pref_helper .Lboot_after
    lds.l @r15+,pr
    rts
    nop
    .align 2
.Lboot_before: .long p199_pref_boot_before
.Lboot_original: .long IP_BOOT_ORIGINAL
.Lboot_after: .long p199_pref_boot_after
    .size p199_pref_boot_hook,.-p199_pref_boot_hook

    .section .text.p199_pref_reset_hook,"ax"
    .align 2
    .global p199_pref_reset_hook
    .type p199_pref_reset_hook,@function
p199_pref_reset_hook:
    sts.l pr,@-r15
    p199_pref_helper .Lreset_before
    mov.l .Lreset_original,r0
    jsr @r0
    nop
    p199_pref_helper .Lreset_after
    lds.l @r15+,pr
    rts
    nop
    .align 2
.Lreset_before: .long p199_pref_reset_before
.Lreset_original: .long IP_RESET_ORIGINAL
.Lreset_after: .long p199_pref_reset_after
    .size p199_pref_reset_hook,.-p199_pref_reset_hook
