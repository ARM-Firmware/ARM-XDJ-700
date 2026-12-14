/* The panel passes the entry address in r1 and reads it again on return. */
.section .text
.balign 4
.global arm_read
arm_read:
 mov.l r1,@-r15
 sts.l pr,@-r15
 mov.l @r1,r4
 mov.l .Lget,r2
 jsr @r2
 nop
 lds.l @r15+,pr
 rts
 mov.l @r15+,r1
.balign 4
.Lget: .long arm_option
.section .note.GNU-stack,"",@progbits
