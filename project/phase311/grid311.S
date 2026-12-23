/* SPDX-License-Identifier: GPL-3.0
 * Integrates with the 700EVO gc_own registry as relocated by ARM 3.00.
 * Synchronous DB reply only. No display, audio, IRQ or mirror hook.
 */
.section .text
.balign 4
.global receive, emergency, no_legacy, dispose, other_free
receive:
 sts.l pr,@-r15
 mov #124,r0
 mov.l @(r0,r14),r4
 mov.l .Lown,r0
 jsr @r0
 nop
 cmp/eq r0,r4
 bt .Lmiss
 tst r0,r0
 bt .Lmiss
 /* Commit +104 only with a fully published conversion. r5 was saved
    in gc_own. r6 is ANA_GRID-4 at the DB call site. */
 mov r0,r5
 mov #120,r0
 mov.l @(r0,r14),r1
 mov r6,r0
 mov.l r1,@(r0,r13)
 mov.w .Loffset,r0
 mov.l @(r0,r14),r0
 mov.w r0,@(20,r5)
.Lret:
 lds.l @r15+,pr
 rts
 mov r5,r0
.Lmiss:
 mov r4,r5
 tst r4,r4
 bt .Lret
 mov.l @(4,r4),r0
 tst r0,r0
 bt .Lret
 mov.l @r15,r0
 mov.l .Ldbreturn,r1
 cmp/eq r0,r1
 bt .Ldrop
 bra .Lret
 mov #0,r5
.Ldrop:
 /* Failed DB reply: +100..114 initialized at 801c8be. Never run
    the MK2 non-null consumer. An already owned source stays owned. */
 lds.l @r15+,pr
 mov.l .Lreg,r1
 mov #32,r2
.Lscan:
 mov.l @(24,r1),r0
 tst r0,r0
 bt .Lnext
 mov.l @(8,r1),r0
 cmp/eq r0,r4
 bt .Ldone
.Lnext:
 dt r2
 bf/s .Lscan
 add #32,r1
 /* Only a private contiguous DB allocation may follow the same
    native disposal branch as a DB reply with no beat entries. */
 mov.l @(16,r4),r0
 mov r4,r1
 add #20,r1
 cmp/eq r0,r1
 bf .Ldone
 mov.l @(4,r4),r2
 mov.l .Lnatlimit,r0
 cmp/hi r0,r2
 bt .Ldone
 shll2 r2
 shll2 r2
 add #21,r2
 mov.l .Lrefs,r1
.Lword:
 mov.l @r1+,r0
 tst r0,r0
 bt .Ldiscard
 mov.l @r0,r0
 sub r4,r0
 cmp/hs r2,r0
 bt .Lword
.Ldone:
 mov.l .Lend,r0
 jmp @r0
 nop
.Ldiscard:
 mov.l .Ldbfree,r0
 jmp @r0
 nop
.balign 4
no_legacy:
 rts
 mov r4,r0
.balign 4
emergency:
 /* r11 owns a CLAIMED record. Header +28 retains the old allocation
    failure counter. Claim at most two contiguous 40960-byte halves.
    The existing fill initializes 28 + 20*(n+1) bytes. */
 mov.l .Lreg,r1
 add #-48,r1
 mov.l @(28,r1),r0
 add #1,r0
 mov.l r0,@(28,r1)
 mov.w .Lfull,r0
 cmp/hi r0,r10
 bt .Lnone
 mov.l .Lbuf,r12
 mov.l .Lowners,r1
 mov.l .Lpool,r2
 mov.l @r2,r2
 mov.w .Lsmall,r0
 mov #0,r5
 cmp/hi r0,r10
 bf .Lclaim
 mov #1,r5
.Lclaim:
 stc sr,r3
 mov r3,r0
 or #240,r0
 ldc r0,sr
.Ltry:
 mov.l @r1,r0
 tst r0,r0
 bf .Lother
 tst r5,r5
 bt .Lfirst
 mov.l @(4,r1),r0
 tst r0,r0
 bf .Lnextbuf
 mov.l r11,@(4,r1)
.Lfirst:
 bra .Lwon
 mov.l r11,@r1
.Lother:
 tst r5,r5
 bf .Lnextbuf
 mov.l @(4,r1),r0
 tst r0,r0
 bf .Lnextbuf
 mov.l r11,@(4,r1)
 mov.l .Lhalf,r0
 bra .Lwon
 add r0,r12
.Lnextbuf:
 tst r2,r2
 bt .Llost
 mov r2,r12
 mov #0,r2
 bra .Ltry
 add #16,r1
.Lwon:
 ldc r3,sr
 mov.l .Lfill,r0
 jmp @r0
 nop
.Llost:
 ldc r3,sr
.Lnone:
 mov #0,r0
 mov.l r0,@(24,r11)
 mov.l .Lback,r0
 jmp @r0
 nop
.balign 4
dispose:
 /* go_sweep holds this entry FREEING after its existing reference
    checks and grace period. Its second call frees only the DB block. */
 mov.l @(8,r8),r0
 cmp/eq r0,r4
 bt .Lheap
 mov.l .Lowners,r1
 mov #0,r2
 mov.l @r1,r0
 cmp/eq r0,r8
 bt .La
 mov.l @(4,r1),r0
 cmp/eq r0,r8
 bt .Lb
 mov.l @(16,r1),r0
 cmp/eq r0,r8
 bt .Lc
 mov.l @(20,r1),r0
 cmp/eq r0,r8
 bt .Ld
 bra .Lheap
 nop
.Lc:
 add #16,r1
.La:
 /* Aligned owner words. With the entry unpublished, another claim
    may take a cleared half but never belongs to this FREEING entry. */
 mov.l r2,@r1
 mov.l @(4,r1),r0
 cmp/eq r0,r8
 bf .Lskip
.Lb:
 mov.l r2,@(4,r1)
 bra .Lskip
 nop
.Ld:
 mov.l r2,@(20,r1)
.Lskip:
 rts
 mov #0,r0
.balign 4
other_free:
 /* Late unregistered passes through the ordinary gfree entry must
    never forward a reserved block to edbfree. */
 mov.l .Lbuf,r1
 mov.l .Lhalf,r2
 cmp/eq r1,r4
 bt .Lskip
 add r2,r1
 cmp/eq r1,r4
 bt .Lskip
 mov.l .Lpool,r1
 mov.l @r1,r1
 tst r1,r1
 bt .Lheap
 cmp/eq r1,r4
 bt .Lskip
 add r2,r1
 cmp/eq r1,r4
 bt .Lskip
.Lheap:
 mov.l .Lfree,r0
 jmp @r0
 nop
.balign 2
.Loffset: .word 0x88
.Lfull: .word 4095
.Lsmall: .word 2045
.balign 4
.Lown: .long 0x08051624
.Ldbreturn: .long 0x0801c918
.Ldbfree: .long 0x0801c9d0
.Lend: .long 0x0801ca4a
.Lreg: .long 0x08c1b910
.Lrefs: .long 0x080518b4
.Lowners: .long 0x08c06364
.Lbuf: .long 0x08c063b0
.Lpool: .long 0x08c1a3e0
.Lhalf: .long 40960
.Lfill: .long 0x080516de
.Lback: .long 0x08051760
.Lfree: .long 0x08c52942
.Lnatlimit: .long 0x00ffffff


/* go_sweep, after restoring SR. The caller's incoming DB source
   is the saved r8 on this frame. Even if the retired conversion was
   the last one registered, the DB allocation must survive a repeat
   reply. Do not retain the retired conversion itself. */
.balign 4
.global deduplicate
deduplicate:
 mov.l @(16,r15),r0
 cmp/eq r0,r4
 bt .Lkeep_src
 mov r4,r11
 mov.l .Ltable,r1
 mov #32,r12
.Lvisit:
 cmp/eq r1,r8
 bt .Ladv
 mov.l @(24,r1),r0
 tst r0,r0
 bt .Ladv
 mov.l @(8,r1),r0
 cmp/eq r4,r0
 bt .Lkeep_src
.Ladv:
 dt r12
 bf/s .Lvisit
 add #32,r1
 bra .Lretire
 nop
.Lkeep_src:
 mov #0,r11
.Lretire:
 mov.l .Lretire_pc,r0
 jmp @r0
 nop
.balign 4
.Ltable: .long 0x08c1b910
.Lretire_pc: .long 0x08051840
