.little
.text
.balign 4
.global wheel
/* The stock page reset at 08dc092a stops the title only. The secondary
   is rebuilt immediately after the title loop. Retire our previous artist
   there, before a new row can measure or reuse that surface. */
wheel:
 mov.l .Lbank,r1
 mov.l @(52,r1),r0
 tst r0,r0
 bf .Lowner
 mov.l @(28,r1),r0
 tst r0,r0
 bt .Lpaint
.Lowner:
 mov.l @(24,r1),r2
 mov.l .Lfirst,r3
 mov.w .Lstride,r7
 mov #7,r0
.Lfind:
 cmp/eq r2,r3
 bt .Ldirty
 add r7,r3
 dt r0
 bf .Lfind
 bra .Lpaint
 nop
/* Match DBE59E: leave the live scroll untouched on a clean repaint.
   r2 points at the previous artist, 62 bytes past its row flags. */
.Ldirty:
 mov.l .Lprev,r1
 mov.l .Lui,r3
 mov.l @(16,r1),r7
 mov.l @(4,r3),r0
 cmp/eq r0,r7
 bf .Lstop
 mov.l @(20,r1),r7
 mov.l @(12,r3),r0
 cmp/eq r0,r7
 bf .Lstop
 mov.l .Lstate,r3
 mov.l @(24,r1),r7
 mov.l @(4,r3),r0
 cmp/eq r0,r7
 bf .Lstop
 mov.l @(28,r1),r7
 mov.l @(12,r3),r0
 cmp/eq r0,r7
 bf .Lstop
 mov.l .Lfront,r1
 mov.b @r1,r0
 tst #4,r0
 bf .Lstop
 tst #16,r0
 bt .Lpaint
 add #-62,r2
 mov.b @r2,r0
 tst #4,r0
 bt .Lpaint
.Lstop:
 sts.l pr,@-r15
 sts.l fpscr,@-r15
 mov.l .Lretire,r1
 jsr @r1
 mov #1,r4
 lds.l @r15+,fpscr
 lds.l @r15+,pr
.Lpaint:
 mov.l .Lpage,r1
 jmp @r1
 nop
.balign 4
.Lfirst: .long 0x0ba3ae2a
.Lstride: .word 544
.balign 4
.Lretire: .long 0x08dc03f0
.Lpage: .long 0x08dbdb30
.Lprev: .long 0x0ba6ae6c
.Lui: .long 0x0e7369e8
.Lstate: .long 0x0ba39a60
.Lfront: .long 0x0ba3abc0
.org 0xa0
.global wheel_event
/* The start and tick share this dispatch entry. r1 holds the saved event, r5
   the column. Never repaint a stopped artist from an old queued tick. */
wheel_event:
 mov r1,r6
 tst r5,r5
 bt .Lstart
 mov.l .Lbank,r1
 mov.l @(24,r1),r2
 mov.l .Lbase,r3
 mov.w .Lstep,r7
 mov #7,r0
.Lscan:
 cmp/eq r2,r3
 bt .Lcheck
 add r7,r3
 dt r0
 bf .Lscan
 bra .Ldispatch
 nop
.Lcheck:
 mov.l @(52,r1),r0
 cmp/eq r6,r0
 bf .Ldrop
.Ldispatch:
 mov r6,r0
 cmp/eq #5,r0
 bt .Ltick
.Lstart:
 mov.l .Lbegin,r1
 jmp @r1
 nop
.Ltick:
 mov.l .Lnext,r1
 jmp @r1
 nop
.Ldrop:
 rts
 mov #0,r0
.balign 4
.Lbank: .long 0x0e735ca4
.Lbase: .long 0x0ba3ae2a
.Lstep: .word 544
.balign 4
.Lbegin: .long 0x08dbfd24
.Lnext: .long 0x08dc0118
