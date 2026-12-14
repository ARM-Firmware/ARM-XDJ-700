OUTPUT_ARCH(sh)
ENTRY(playlist_get)
SECTIONS {
 . = 0x092a1000;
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
 ASSERT(. <= 0x092e0000, "upper browser limit")
 .icons : { *(.icons) }
 /DISCARD/ : { *(.comment .note* .eh_frame*) }
}
