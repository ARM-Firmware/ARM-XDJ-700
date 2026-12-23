/* SPDX-License-Identifier: GPL-3.0
 * 3.11. Single producer (calibrated touch), single consumer (PE GUI).
 * The GUI still snapshots write once per service and dispatches at most 8.
 * Stale slots count against the snapshot, not against the dispatch budget.
 * No calls, no stack or system-register access. IRQ activity is not masked.
 */
.section .text
.balign 4
.global queue_push, queue_pop
queue_push:
 /* r0 = write & 15, r1 = write, r3 = UI. Only r0 and r5 used as scratch. */
 shll2 r0
 mov r0,r5
 shll2 r0
 add r5,r0
 mov.l .Lslots,r5
 add r5,r0
 mov.l r2,@r0
 mov.l r4,@(4,r0)
 mov.l r6,@(8,r0)
 mov.l r7,@(12,r0)
 mov.l .Ltimer,r5
 mov.l @r5,r5
 mov.l r5,@(16,r0)
 mov.l .Lpublish,r5
 jmp @r5
 nop

 .org 0x20
queue_pop:
 /* r0 = read, r1 = read, r8 = UI. Never return the slot until all five
  * words have been read. The original implementation read the generation
  * in a delay slot after making this space available to the producer. */
 and #15,r0
 shll2 r0
 mov r0,r2
 shll2 r0
 add r2,r0
 mov.l .Lslots,r2
 add r2,r0
 mov.l @(16,r0),r2
 mov.l .Ltimer,r3
 mov.l @r3,r3
 sub r2,r3
 mov #125,r2
 cmp/hi r2,r3
 mov.l @r0,r13
 mov.l @(4,r0),r3
 mov.l @(8,r0),r7
 mov.l @(12,r0),r2
 add #1,r1
 mov.l r1,@(48,r8)
 bt .Lstale
 cmp/eq r9,r3
 bf .Linvalid
 /* Existing epoch, generation, media state and native jump restrictions. */
 mov.l .Lvalidate,r0
 jmp @r0
 nop
.Linvalid:
 mov.l .Lnext,r0
 jmp @r0
 nop
.Lstale:
 mov.l .Lskip,r0
 jmp @r0
 nop
.balign 4
.Lslots:    .long 0x091c52b0
/* OS millisecond counter low word, not the adjustable time-of-day offset. */
.Ltimer:    .long 0x0b0e5d10
.Lpublish:  .long 0x091bf41a
.Lvalidate: .long 0x091bf0f0
.Lnext:     .long 0x091bf138
.Lskip:     .long 0x091bf13a

/* Both inline veneers are 4-byte aligned in the original executable.
 * They jump, preserving PR. */
.section .putstub,"ax"
.balign 4
 mov.l .Lpush,r5
 jmp @r5
 and #15,r0
 nop
.Lpush: .long 0x091c5210

.section .getstub,"ax"
.balign 4
 mov.l @(48,r8),r1
 mov.l .Lpop,r0
 jmp @r0
 mov r1,r0
.Lpop: .long 0x091c5230
