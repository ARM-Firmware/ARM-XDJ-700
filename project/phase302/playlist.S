/* Target ABI: the factory functions keep the non-volatile SH registers
 * and callers may use MACL across calls (e.g. DA:D2A8). Keep it too. */
.little
.section .text.head,"ax"
.macro save_state
 sts.l pr,@-r15
 sts.l mach,@-r15
 sts.l macl,@-r15
 sts.l fpscr,@-r15
.endm
.macro restore_state
 lds.l @r15+,fpscr
 lds.l @r15+,macl
 lds.l @r15+,mach
 lds.l @r15+,pr
 rts
 nop
.endm

.global playlist_get,playlist_return,playlist_read,playlist_put
.balign 4
playlist_get:
 /* Called only from the USB dbserver page loop at 08BBE324.
    Preserve the fifth argument and the exact native return index.
    No extra work on other players' requests, SD, file or info lists. */
 mov #64,r0
 mov.l @(r0,r15),r1
 mov.l @(20,r1),r1
 mov.l .Lmask,r2
 and r2,r1
 mov.l .Lusb,r2
 cmp/eq r2,r1
 bf .Loriginal
 mov.l @r15,r0
 save_state
 add #-32,r15
 mov.l r0,@r15
 mov.l r5,@(4,r15)
 mov.l r4,@(28,r15)
 mov #0,r0
 mov.l r0,@(8,r15)
 mov.l .Lget,r1
 jsr @r1
 nop
playlist_return:
 mov.l r0,@(24,r15)
 cmp/pz r0
 bf .Lexit
 mov.l @(8,r15),r0
 tst r0,r0
 bt .Lexit
 mov.l .Laccept,r1
 mov r15,r4
 jsr @r1
 mov r8,r5
.Lexit:
 mov.l @(24,r15),r0
 add #32,r15
 restore_state
.Loriginal:
 mov.l .Lget,r1
 jmp @r1
 nop
.balign 4
.Lmask: .long 0xff00ffff
.Lusb: .long 0x301
.Lget: .long 0x08ce08cc
.Laccept: .long accept_row

playlist_read:
 /* Only the title path uses column 4. Call through for any other text. */
 mov r5,r0
 cmp/eq #4,r0
 bf .Lplain
 save_state
 mov.l .Lread,r0
 jsr @r0
 nop
 restore_state
.Lplain:
 mov.l .Lnative,r0
 jmp @r0
 nop
.balign 4
.Lread: .long capture_title
.Lnative: .long 0x08e12db0

playlist_put:
 /* Two native callers pass a borrowed string and a length on the stack. */
 mov.l @r15,r0
 mov.l @(4,r15),r1
 save_state
 mov.l r1,@-r15
 mov.l r0,@-r15
 mov.l .Lput,r0
 jsr @r0
 nop
 add #8,r15
 restore_state
.balign 4
.Lput: .long append_text

/* Original list clear entry. Discard only the matching list's generation,
   never dereference a remembered pointer. No native stack growth. */
.global playlist_clear
playlist_clear:
 mov.l .Lowner,r1
 mov.l @r1,r2
 cmp/eq r4,r2
 bf .Lkeep
 mov.l .Lrevision,r1
 mov.l @r1,r2
 add #1,r2
 mov.l r2,@r1
.Lkeep:
 mov.l .Lclear,r1
 jmp @r1
 nop
.balign 4
.Lclear: .long 0x08ce0490
.Lowner: .long list_cookie
.Lrevision: .long revision

/* Fixed-size x coordinates. Unchanged paths for 8, 22 and default. */
.section .icons,"ax"
.macro position src,dst
 mov \src,r0
 cmp/eq #4,r0
 mov #86,\dst
 bt/s .Ldone\@
 shll2 \dst
 cmp/eq #8,r0
 bt/s .Ldone\@
 add #23,\dst
 cmp/eq #22,r0
 bt/s .Ldone\@
 add #-25,\dst
 bra .Ldone\@
 add #68,\dst
 nop
 nop
.Ldone\@:
.endm
 position r1,r13
 position r1,r13
 mov r2,r5
 position r13,r12
