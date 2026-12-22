/* SPDX-License-Identifier: GPL-3.0
  Transactional insertion in the native 4-record ANLZ cache.
  Native add has already incremented count OR shifted after eviction.
  r12 is the destination byte offset. r10=cache, r11=working record.
  Retire temporary tags on the confirmed getter miss only. */
.section .text
.balign 4
.global entry, release
entry:
 sts.l pr,@-r15
 mov.l .Lalloc,r5
 jsr @r5
 nop
 lds.l @r15+,pr
 tst r0,r0
 bf .Lreturn
 mov.l .Lmask,r2
 sts fpscr,r1
 and r2,r1
 lds r1,fpscr
 mov r12,r1
 shlr2 r1
 mov.w .Lcount,r0
 mov.l r1,@(r0,r10)
 add #4,r0
 add r12,r0
 mov #0,r1
 mov.l r1,@(r0,r10)
 mov.l @r15,r1
 mov.l .Lgetter,r2
 cmp/eq r1,r2
 bf .Ldone
 mov.l .Ldrop,r1
 jsr @r1
 mov r11,r4
.Lafter:
 mov.l .Lmask,r2
 sts fpscr,r1
 and r2,r1
 lds r1,fpscr
 mov.l .Lreset,r1
 jsr @r1
 mov r11,r4
.Ldone:
 mov.l .Ldonepc,r1
 jmp @r1
 mov #0,r0
.Lreturn:
 rts
 nop
.balign 4
release:
 /* Preserve ordinary frees. Only the working record embedded within
    the cache is not heap owned. Match BOTH return sites. */
 sts pr,r0
 mov.l .Ltail,r1
 cmp/eq r1,r0
 bf .Lordinary
 mov.l @(8,r15),r0
 mov.l .Lafterpc,r1
 cmp/eq r1,r0
 bf .Lordinary
 rts
 mov #0,r0
.Lordinary:
 mov.l .Lfree,r1
 jmp @r1
 nop
.balign 4
.Lalloc: .long 0x08c54d44
.Lmask: .long 0xffe7ffff
.Lgetter: .long 0x08d02838
.Ldrop: .long 0x08d04e18
.Lreset: .long 0x08d0510e
.Ldonepc: .long 0x08d04614
.Ltail: .long 0x08d04fb2
.Lafterpc: .long 0x091c5f00+(.Lafter-entry)
.Lfree: .long 0x08c54d72
.Lcount: .word 0x464
