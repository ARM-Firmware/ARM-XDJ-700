/* Entry at native 08DBC4E8's existing literal. Non-Blue tails into the exact
 * previous palette adapter, with all its live input registers restored.
 * Blue receives native height r14, palette index r13 and column r9.
 * The integer-only C leaf preserves r8-r14 and does not touch any FPU state. */
 .section .text.pe_blue_bridge,"ax"
 .align 2
 .global pe_blue_bridge
pe_blue_bridge:
 mov.l r1,@-r15
 mov.l .Lflags,r0
 mov.l @r0,r1
 mov.l .Lmagic,r0
 cmp/eq r0,r1
 bf .Lnative
 mov.l .Lflags,r0
 mov.l @(4,r0),r0
 tst #4,r0
 bf .Lnative
 mov.l @r15+,r1
 /* Original local stack: pitch in pixels +0, mapped canvas +4. */
 mov.l @(4,r15),r4
 mov r9,r0
 shll r0
 add r0,r4
 mov.l @r15,r5
 shll r5
 mov r13,r6
 extu.b r14,r7
 sts.l pr,@-r15
 mov.l .Ldraw,r0
 jsr @r0
 nop
 lds.l @r15+,pr
 mov.l .Lnext,r0
 jmp @r0
 nop
.Lnative:
 mov.l @r15+,r1
 mov.l .Loriginal,r0
 jmp @r0
 nop
 .align 2
.Lflags: .long 0x080f7f0c
.Lmagic: .long 0x50313953
.Ldraw: .long pe_blue_column
.Lnext: .long 0x08dbc580
.Loriginal: .long 0x080fb0b4
 .section .note.GNU-stack,"",@progbits
