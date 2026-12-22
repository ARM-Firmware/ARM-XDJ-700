/* SPDX-License-Identifier: GPL-3.0
  Adapted for GNU SuperH assembly from 700EVO XDJ-700-EVO 1.0.2
  build_link.py anlz_src, local ARM address space. Preserve DAT/EXT and
  named extensions at the SAME slot when refreshing a single record.
  Additional calls use only the original synchronous cache operations. */
.section .text
.balign 4
.global ac_hit, ac_merge
ac_hit:
    sts.l pr,@-r15
    mov.l r8,@-r15
    mov.l r9,@-r15
    mov.l r10,@-r15
    mov r4,r8
    mov r5,r9
    sts fpscr,r1
    mov.l P_acfmask,r2
    and r2,r1
    lds r1,fpscr
    mov.l P_acchk,r0
    jsr @r0
    nop
    mov r0,r10
    cmp/eq #1,r0
    bf ah_out
    mov.l @r14,r1
    mov.l P_acmagic,r2
    cmp/eq r2,r1
    bf ah_out
    mov.w P_acw,r4
    add r14,r4
    mov r9,r5
    sts fpscr,r1
    mov.l P_acfmask,r2
    and r2,r1
    lds r1,fpscr
    mov.l P_acchk,r0
    jsr @r0
    nop
    cmp/eq #1,r0
    bt ah_out
    mov.w P_acw,r4
    add r14,r4
    mov r8,r5
    sts fpscr,r1
    mov.l P_acfmask,r2
    and r2,r1
    lds r1,fpscr
    mov.l P_accopy,r0
    jsr @r0
    nop
ah_out:
    mov r10,r0
    mov.l @r15+,r10
    mov.l @r15+,r9
    mov.l @r15+,r8
    lds.l @r15+,pr
    rts
    nop


ac_merge:
    tst r5,r5
    bt am_stock
    mov.l @r4,r0
    mov.l @r5,r1
    cmp/eq r0,r1
    bf am_stock
    mov.l @(4,r4),r0
    mov.l @(4,r5),r1
    cmp/eq r0,r1
    bf am_stock
    sts.l pr,@-r15
    mov.l r8,@-r15
    mov.l r9,@-r15
    mov.l r10,@-r15
    mov.l r11,@-r15
    mov.l r12,@-r15
    mov.l r13,@-r15
    mov r4,r8
    mov r5,r9
    mov #1,r13
    mov.w P_acdst,r0
    mov.l @(r0,r9),r1
    cmp/eq r13,r1
    bf am_ext
    mov.l @(r0,r8),r1
    cmp/eq r13,r1
    bt am_ext
    mov.w P_acdat,r0
    mov r8,r4
    add r0,r4
    mov r9,r5
    add r0,r5
    mov.w P_acdlen,r6
    sts fpscr,r1
    mov.l P_acfmask,r2
    and r2,r1
    lds r1,fpscr
    mov.l P_acmemcpy,r0
    jsr @r0
    nop
am_ext:
    mov.w P_acest,r0
    mov.l @(r0,r9),r1
    cmp/eq r13,r1
    bf am_slots
    mov.l @(r0,r8),r1
    cmp/eq r13,r1
    bt am_slots
    mov.w P_acext,r0
    mov r8,r4
    add r0,r4
    mov r9,r5
    add r0,r5
    mov.w P_acelen,r6
    sts fpscr,r1
    mov.l P_acfmask,r2
    and r2,r1
    lds r1,fpscr
    mov.l P_acmemcpy,r0
    jsr @r0
    nop
am_slots:
    mov.w P_acslot,r10
    mov #3,r11
am_sl:
    mov r9,r4
    add r10,r4
    mov r8,r5
    add r10,r5
    mov.w @r4,r1
    tst r1,r1
    bt am_next
    mov #0x6c,r0
    mov.l @(r0,r4),r1
    cmp/eq r13,r1
    bf am_next
    mov.w @r5,r1
    tst r1,r1
    bf am_next
    mov.w P_acslot,r6
    add r8,r6
    mov #3,r7
am_nj:
    mov r4,r1
    mov r6,r2
    mov #5,r3
am_ch:
    mov.w @r1+,r0
    mov.w @r2+,r12
    cmp/eq r0,r12
    bf am_jn
    tst r0,r0
    bt am_next
    dt r3
    bf am_ch
    bra am_next
    nop
am_jn:
    mov.w P_acstride,r0
    add r0,r6
    dt r7
    bf am_nj
    mov r4,r0
    mov r5,r4
    mov r0,r5
    mov.w P_acstride,r6
    sts fpscr,r1
    mov.l P_acfmask,r2
    and r2,r1
    lds r1,fpscr
    mov.l P_acmemcpy,r0
    jsr @r0
    nop
am_next:
    mov.w P_acstride,r0
    add r0,r10
    dt r11
    bf am_sl
    mov r8,r4
    mov r9,r5
    mov.l @r15+,r13
    mov.l @r15+,r12
    mov.l @r15+,r11
    mov.l @r15+,r10
    mov.l @r15+,r9
    mov.l @r15+,r8
    lds.l @r15+,pr
am_stock:
    sts fpscr,r1
    mov.l P_acfmask,r2
    and r2,r1
    lds r1,fpscr
    mov.l P_acback,r0
    jmp @r0
    nop

    .balign 2
P_acw:
    .word 0x478
P_acdst:
    .word 0x270
P_acdat:
    .word 0x210
P_acdlen:
    .word 0xba0
P_acest:
    .word 0xe10
P_acext:
    .word 0xdb0
P_acelen:
    .word 0x394
P_acslot:
    .word 0x1144
P_acstride:
    .word 0x2a8
    .balign 4
P_acfmask:
    .long 0xffe7ffff
P_acchk:
    .long 0x8d0555a
P_accopy:
    .long 0x8d04928
P_acback:
    .long 0x8d048de
P_acmemcpy:
    .long 0x8e1d2e0
P_acmagic:
    .long 0xbfa14c7e
