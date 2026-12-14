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
 /* 08BBE324 has pushed one word below the 120-byte page frame.
    The private 24-byte tail belongs only to this request, never to
    the native menu or the transport. Invalidate it on every row. */
 mov #100,r0
 mov #0,r2
 mov.l r2,@(r0,r15)
 mov #64,r0
 mov.l @(r0,r15),r3
 mov.l @(20,r3),r1
 mov.l .Lmask,r2
 and r2,r1
 mov.l .Lusb,r2
 cmp/eq r2,r1
 bf .Loriginal
 mov.l @(20,r3),r0
 shlr16 r0
 shlr8 r0
 tst r0,r0
 bt .Lrun
 mov #4,r2
 cmp/hi r2,r0
 bt .Loriginal
 mov.b @(7,r3),r0
 cmp/eq #6,r0
 bf .Loriginal
 mov.l @(40,r3),r1
 shlr16 r1
 mov.w .Lkey,r2
 cmp/eq r2,r1
 bt .Lknown
 add #2,r2
 cmp/eq r2,r1
 bf .Loriginal
.Lknown:
 mov.l @(28,r3),r1
 mov #9,r2
 cmp/hi r2,r1
 bt .Loriginal
 mov.l @(20,r3),r0
 shlr16 r0
 extu.b r0,r0
 cmp/eq #1,r0
 bt .Lrun
 cmp/eq #6,r0
 bf .Loriginal
.Lrun:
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
 mov #112,r0
 mov.l @(r0,r15),r1
 mov.l @(20,r1),r0
 shlr16 r0
 shlr8 r0
 tst r0,r0
 bf .Lexport
 mov.l .Laccept,r1
 mov r15,r4
 jsr @r1
 mov r8,r5
 bra .Lexit
 nop
.Lexport:
 /* Capture only scalar IDs. No borrowed text or cursor crosses tasks. */
 mov r15,r1
 add #100,r1
 mov.l @(8,r15),r0
 mov.l r0,@(48,r1)
 mov.l @(12,r15),r0
 mov.l r0,@(52,r1)
 mov.l @(16,r15),r0
 mov.l r0,@(56,r1)
 mov.l @(20,r15),r0
 mov.l r0,@(60,r1)
 mov.l @(28,r15),r0
 add #4,r1
 mov.l r0,@(60,r1)
.Lexit:
 mov.l @(24,r15),r0
 add #32,r15
 restore_state
.Loriginal:
 mov.l .Lget,r1
 jmp @r1
 nop
.balign 4
.Lmask: .long 0x0000ffff
.Lusb: .long 0x301
.Lget: .long 0x08ce08cc
.Laccept: .long accept_row
.Lkey: .word 0x4c33
.balign 4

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
 mov.l .Lremote,r1
 mov.l @r1,r2
 cmp/eq r4,r2
 bf .Llocal
 mov #0,r2
 mov.l r2,@r1
.Llocal:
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
.Lremote: .long remote_cookie
.Lowner: .long list_cookie
.Lrevision: .long revision

/* Called only at the four request literals used by the paired browser
 * tables. Preserve the search, sorting and match arguments. The XDJ-700
 * reads the low half of argument six (08BBDF70..74). Offer the extension
 * only with a vacant high half, on a remote USB rekordbox page. */
.global link_request,link_send
link_request:
 tst r4,r4
 bt .Lrequest
 mov #9,r1
 cmp/hi r1,r7
 bt .Lrequest
 tst r7,r7
 bt .Lrequest
 mov.l @(4,r4),r0
 cmp/eq #3,r0
 bf .Lrequest
 mov.l @(8,r4),r0
 cmp/eq #1,r0
 bf .Lrequest
 mov.l @r4,r1
 tst r1,r1
 bt .Lrequest
 mov.l @(4,r1),r0
 tst r0,r0
 bt .Lrequest
 mov.l @(8,r15),r1
 mov r1,r0
 shlr16 r0
 tst r0,r0
 bf .Lrequest
 mov.l .Lhint,r0
 or r0,r1
 mov.l r1,@(8,r15)
.Lrequest:
 mov.l .Lrender,r0
 jmp @r0
 nop
.balign 4
.Lhint: .long 0x4c350000
.Lrender: .long 0x08b742b4

/* The shared send literal is also used by a different native loop. Only
 * the checked call at BBE3B4 owns the scalar tail prepared by playlist_get.
 * Run after native row allocation and before ownership passes to the queue. */
link_send:
 sts pr,r0
 mov.l .Lsite,r1
 cmp/eq r1,r0
 bf .Ldispatch
 mov #96,r0
 mov.l @(r0,r15),r1
 tst r1,r1
 bt .Ldispatch
 mov r15,r0
 save_state
 mov.l r4,@-r15
 mov.l r5,@-r15
 mov.l r6,@-r15
 mov.l r7,@-r15
 mov.l .Lanswer,r1
 jsr @r1
 mov r0,r4
 mov.l @r15+,r7
 mov.l @r15+,r6
 mov.l @r15+,r5
 mov.l @r15+,r4
 lds.l @r15+,fpscr
 lds.l @r15+,macl
 lds.l @r15+,mach
 lds.l @r15+,pr
.Ldispatch:
 mov.l .Lsend,r0
 jmp @r0
 nop
.balign 4
.Lsite: .long 0x08bbe3b8
.Lanswer: .long respond
.Lsend: .long 0x08bd3234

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
