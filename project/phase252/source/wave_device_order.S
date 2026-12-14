.little
.text
.align 2
.global pe_wave_device_order
.type pe_wave_device_order,@function
pe_wave_device_order:
 /* SH7724 SH4A SYNCO. Older --isa=sh4 assembler uses its verified encoding. */
 .word 0x00ab
 rts
 nop
.size pe_wave_device_order,.-pe_wave_device_order
.section .note.GNU-stack,"",@progbits
