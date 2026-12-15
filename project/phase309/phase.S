/* SPDX-License-Identifier: GPL-3.0
 * Place the existing commit and return labels to assemble displacements.
 * Only [0x16,0x24) replaces code at 0x080f9e70. In the native fallback
 * r13 and r10 both hold &state, r14 = bar length and r8 = unsigned now.
 * Keep the original unsigned comparison. Advance by one whole bar rather
 * than resetting the clock to this display tick. The common path computes
 * the remaining modulo, including after several missed bars and wrap.
 */
.section .text
.balign 2
.Lstore:
    mov.l r3,@(16,r13)
.Lunchanged:
    nop
    .org 0x16
.global keep_phase
keep_phase:
    mov.l @(16,r10),r3
    mov r8,r7
    sub r3,r7
    cmp/hs r7,r14
    bt/s .Lunchanged
    add r14,r3
    bf .Lstore
