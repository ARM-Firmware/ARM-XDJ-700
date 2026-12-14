OUTPUT_ARCH(sh)
ENTRY(playlist_get)
SECTIONS {
 . = 0x09286a00;
 .patch : {
  *(.text.head)
  *(.text .text.*)
  *(.rodata .rodata.*)
  *(.data .data.*)
  . = ALIGN(4);
 }
 state_begin = .;
 .bss (NOLOAD) : { *(.bss .bss.* COMMON) }
 state_end = .;
 ASSERT(. <= 0x09289000, "would overlap 3.01 pads")
 .icons : { *(.icons) }
 /DISCARD/ : { *(.comment .note* .eh_frame*) }
}
