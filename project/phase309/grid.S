/* SPDX-License-Identifier: GPL-3.0
 * Inline adaptation for ARM of 700EVO v1.0.2 gc_off.
 * The record is already in r14. gc_own preserves its source in r4.
 * On failure or no grid, leave the 700 header and source untouched.
 * Same caller, return convention and stack depth as the 3.08 wrapper.
 */
.section .text
.balign 4
.global read_grid
read_grid:
    sts.l pr,@-r15
    mov #124,r0
    mov.l @(r0,r14),r4
    mov.l .Lconvert,r0
    jsr @r0
    nop
    mov r0,r5
    cmp/eq r0,r4
    bt .Lexit
    tst r0,r0
    bt .Lexit
    mov.w .Loffset,r0
    mov.l @(r0,r14),r0
    mov.w r0,@(20,r5)
.Lexit:
    lds.l @r15+,pr
    rts
    mov r5,r0
.Loffset:
    .word 0x0088
.balign 4
.Lconvert:
    .long 0x08051624
