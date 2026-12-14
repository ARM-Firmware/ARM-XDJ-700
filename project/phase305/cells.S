.little
.text
.global artist_label,artist_scroll,browser_icon,browser_image
/* r6 is the front row, r1 the widget. Only the second playlist column
   carries L5. Original colour store is in the caller's delay slot. */
.macro l5 reg,no
 mov.w @\reg,r0
 mov.w .Ltag,r3
 cmp/eq r3,r0
 bf \no
 mov.w @(2,\reg),r0
 add #1,r3
 cmp/eq r3,r0
 bf \no
 mov.w @(30,\reg),r0
 add #1,r3
 cmp/eq r3,r0
 bf \no
 mov.l .Lmode,r3
 mov.l @(4,r3),r0
 cmp/eq #4,r0
 bf \no
.endm
.balign 4
artist_label:
 add #42,r6
 tst r6,r6
 bt .Lnull
 mov r13,r0
 cmp/eq #1,r0
 bf .Lresume
 mov.w @(28,r1),r0
 mov.w .Llimit,r3
 cmp/eq r3,r0
 bf .Lcheck
 mov.w .Lnormal,r0
 mov.w r0,@(28,r1)
.Lcheck:
 l5 r6,.Lresume
 mov.w .Llimit,r0
 mov.w r0,@(28,r1)
 add #32,r6
.Lresume:
 mov.l .Lback,r0
 jmp @r0
 exts.w r10,r13
.Lnull:
 mov.l .Lskip,r0
 jmp @r0
 mov r6,r14
/* r11 was adjusted in the original delay slot. r2 is the current
   marquee bank. Keep the two columns independent, no new timer. */
artist_scroll:
 mov.l .Lbase,r13
 mov.l .Lbank,r3
 cmp/eq r2,r3
 bf .Ldone
 add r11,r13
 l5 r13,.Lminus
 add #32,r13
.Lminus:
 sub r11,r13
.Ldone:
 rts
 mov #-16,r12
.balign 4
.Ltag: .word 0xe705
.Llimit: .word 521
.Lnormal: .word 674
.balign 4
.Lmode: .long 0xba39a60
.Lback: .long 0x8db7d10
.Lskip: .long 0x8db7df6
.Lbase: .long 0xba39cfe
.Lbank: .long 0xe735ca4
/* No allocation, no work in a frame tick. r14=column and r11=row
   at DBE4A2. Preserve extra state expected by the native caller. */
browser_icon:
 mov r14,r0
 cmp/eq #1,r0
 bf .Lstock
 mov.l .Lmode2,r0
 mov.l @(4,r0),r0
 cmp/eq #4,r0
 bf .Lstock
 sts.l pr,@-r15
 sts.l macl,@-r15
 sts.l mach,@-r15
 sts.l fpscr,@-r15
 mov.l r4,@-r15
 mov.l r5,@-r15
 mov.l .Lpaint,r1
 mov r11,r4
 jsr @r1
 mov r6,r5
 mov r0,r6
 mov.l @r15+,r5
 mov.l @r15+,r4
 lds.l @r15+,fpscr
 lds.l @r15+,mach
 lds.l @r15+,macl
 lds.l @r15+,pr
.Lstock:
 mov.l .Lnative,r0
 jmp @r0
 nop
/* Only new IDs, never claim any existing image. */
browser_image:
 mov.w .Lid,r0
 cmp/hs r0,r4
 bf .Lprior
 mov r4,r1
 sub r0,r1
 mov #14,r0
 cmp/hs r0,r1
 bt .Lprior
 sts.l macl,@-r15
 mov #44,r3
 mul.l r1,r3
 mov.l .Lrecords,r6
 sts macl,r1
 mov.l .Lrom,r5
 add r1,r6
 mov.l .Lresolve,r1
 mov #24,r0
 jmp @r1
 nop /* original 08b2979c restores MACL */
.Lprior:
 mov.l .Lold,r0
 jmp @r0
 nop
.balign 4
.Lid: .word 0x1200
.balign 4
.Lrecords: .long records
.Lrom: .long 0x8100000
.Lresolve: .long 0x8b29728
.Lold: .long 0x91ea374
.Lmode2: .long 0xba39a60
.Lnative: .long 0x8db7b58
.Lpaint: .long paint_row
