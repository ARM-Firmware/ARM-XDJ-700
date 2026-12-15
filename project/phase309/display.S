/* SPDX-License-Identifier: GPL-3.0
 * ARM 3.09. LCD IRQ positions checked against the pinned application.
 * See 700EVO's fps_FINDINGS.md (6d5d17e). One private word, no counters.
 * Entry after LDINTR bit 2 acknowledged. No calls, no FP, no stack access.
 * r4 = request pointer, r5 = LCDC. r2 is reloaded by the original tail.
 */
.section .text
.balign 4
.global lcd_step
lcd_step:
    mov.l   .Lcool,r2
    mov.l   @r2,r0
    tst     r0,r0
    bt      .Lready
    mov     #0,r0
    mov.l   r0,@r2
.Lidle:
    mov.l   .Lreturn,r1
    jmp     @r1
    nop
.Lready:
    mov.l   @r4,r0
    cmp/eq  #1,r0
    bf      .Lidle
    mov.l   r0,@r2
    mov     #4,r6
    mov.l   .Lcommit,r2
    jmp     @r2
    mov     #0,r1
.balign 4
.Lcool:   .long 0x091c5c40
.Lreturn: .long 0x08d78b3e
.Lcommit: .long 0x08d78b2c
