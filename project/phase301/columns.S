/* Native SH4, little endian. Three in-place blocks, no hooks or new calls.
   Mode in r1 or r13, result in r13 or r12. Both next instructions overwrite T.
   The 4 / 8 / 22 / default cases use only registers, including delay slots. */
.little
.section .text
.macro position src,dst
 mov \src,r0
 cmp/eq #4,r0
 mov #120,\dst
 bt/s .Ldone\@
 shll2 \dst
 cmp/eq #8,r0
 bt/s .Ldone\@
 add #-113,\dst
 cmp/eq #22,r0
 bt/s .Ldone\@
 add #-25,\dst
 bra .Ldone\@
 add #68,\dst
 nop
 nop
.Ldone\@:
.endm
.global edge_before,edge_after,normal
edge_before:
 position r1,r13
edge_after:
 position r1,r13
normal:
 mov r2,r5
 position r13,r12
