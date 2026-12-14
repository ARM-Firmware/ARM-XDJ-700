.little
.text
.balign 4
.global page_flags
/* DBE9E2. The caller has saved PR and checked modes 1/2.
   Input r0=556, r5=544*row+4364*column, r8=column, r13=row.
   Return effective flags in r0. Do not modify either native row. */
page_flags:
 mov.l .Lfront,r1
 add r1,r5
 mov.b @(r0,r5),r0
 tst #192,r0
 bf .Ldone
 mov r0,r4
 mov r8,r0
 cmp/eq #1,r0
 bf .Lkeep
 mov.l .Lmode,r3
 mov.l @r3,r0
 cmp/eq #4,r0
 bf .Lkeep
 mov.l .Lui,r3
 mov.l @(4,r3),r2
 cmp/eq r2,r13
 bf .Lkeep
 mov.l @(8,r3),r2
 cmp/hs r2,r13
 bt .Lkeep
 mov.w .Loffset,r3
 add r5,r3
 mov.w .Lsig,r2
 mov.w @r3,r0
 cmp/eq r2,r0
 bf .Lkeep
 mov.w @(2,r3),r0
 add #1,r2
 cmp/eq r2,r0
 bf .Lkeep
 mov.w @(30,r3),r0
 add #1,r2
 cmp/eq r2,r0
 bf .Lkeep
 add #32,r3
 mov #47,r7
 mov.w .Lwidth,r2
 mov.l .Ladvance,r6
.Lmeasure:
 mov.w @r3+,r0
 tst r0,r0
 bt .Lkeep
 extu.w r0,r0
 mov r0,r1
 shlr8 r1
 tst r1,r1
 bf .Lwide
 mov.b @(r0,r6),r0
 bra .Lsum
 extu.b r0,r0
.Lwide:
 mov #24,r0
.Lsum:
 sub r0,r2
 cmp/pz r2
 bf .Lstart
 dt r7
 bf .Lmeasure
.Lkeep:
 mov r4,r0
.Ldone:
 rts
 nop
.Lstart:
 mov r4,r0
 rts
 or #64,r0
.balign 4
.Lsig: .word 0xe705
.Lwidth: .word 148
.Loffset: .word 586
.balign 4
.Lfront: .long 0xba39ab4
.Lmode: .long 0xba39a64
.Lui: .long 0xe7369e8
.Ladvance: .long 0x8e3c8f4
