.little
.text
.balign 2
.global played
/* In append_text at 092a1c3e r1 points to row+4. The factory
   classifier 08b8ea8c also emits 025b and 0260. As in 08dad946
   the low byte denotes the item and the high bits carry display state.
   Keep the source check at row+14. No store, call, or stack use. */
played:
 mov.b @r1,r0
 cmp/eq #4,r0
 bt .Lsource
 cmp/eq #47,r0
 bt .Lsource
 cmp/eq #90,r0
 bt .Lsource
 cmp/eq #91,r0
 bt .Lsource
 cmp/eq #96,r0
 bf .Lstock
.Lsource:
 mov.w @(10,r1),r0
 mov #1,r2
 extu.w r0,r1
 cmp/hi r2,r1
 bt .Lstock
/* Follow-through is the unchanged ID, artwork, title and epoch check.
   Padding expresses the existing branch target only. Never copy it. */
.org 0xc8
.Lstock:
 nop
