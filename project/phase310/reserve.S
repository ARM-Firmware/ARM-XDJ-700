/* SPDX-License-Identifier: GPL-3.0
 * Two independent error paths, no extra task state.
 * First guard adapted from 700EVO 1.0.2 tg_guard, without counters. */
.section .text
.balign 4
.global tagbuf, reqbuf
tagbuf:
 tst r4,r4
 bf .Lset
 sts pr,r0
 mov.l .Lcaller,r1
 cmp/eq r1,r0
 bf .Lset
 mov.l .Ldrop,r1
 jmp @r1
 nop
.Lset:
 mov.l .Lzero,r1
 jmp @r1
 nop
.balign 4
.Lcaller: .long 0x08d03230
.Ldrop: .long 0x08d0337e
.Lzero: .long 0x08e1d954
.balign 4
reqbuf:
 /* 0x3000 page request. Its only caller reloads r3 through 08b74460. */
 tst r5,r5
 bt .Lempty
 mov.l .Lformat,r3
 jmp @r3
 nop
.Lempty:
 mov.l .Lno_page,r3
 jmp @r3
 nop
.balign 4
.Lformat: .long 0x08b725f4
.Lno_page: .long 0x08b743d8
