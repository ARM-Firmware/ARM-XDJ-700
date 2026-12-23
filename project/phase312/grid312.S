/* SPDX-License-Identifier: GPL-3.0
 * XDJ-700 MAIN 3.12. gc_own at 0x08051706. The verified prelude
 * leaves r0 zero, r3 pointing to 16-byte entries and r6 to the new
 * (private) 20-byte array. r2 is a positive, validated count.
 * r1, r4 and r5 are scratch here, restored by gc_own before return.
 * Source and destination never overlap under the allocation contract.
 */
.section .text
.balign 2
.Lbeat:
 mov.l @r3+,r1
 mov.l @r3+,r4
 mov.l @r3+,r5
 mov.l r1,@r6
 mov.l @r3+,r1
 mov.l r4,@(4,r6)
 mov.l r5,@(8,r6)
 mov.l r1,@(12,r6)
 mov.l r0,@(16,r6)
 dt r2
 bf/s .Lbeat
 add #20,r6
 /* Write the first word of the terminator in the delay slot.
    Keep the original tail intact at 0x08051728. */
 bra .Lrest
 mov.l r2,@r6
 nop
 nop
 nop
 mov.l r2,@r6
.Lrest:
