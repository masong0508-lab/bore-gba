/* The low window ends exactly where EP1 begins. The second ROM window
   follows the entire Last Tram program. No BORE save-slot ROM is reused. */
ENTRY(danny_join)
SECTIONS {
  .ewram 0x02000000 (NOLOAD) : {
    __work = .;
    *(.ewram .ewram.*)
    . = ALIGN(4);
    __work_end = .;
  }
  . = 0x09113000;
  .low : {
    KEEP(*(.board))
    *(.text .text.*)
    *(.rodata .rodata.*)
    . = ALIGN(4);
  }
  .iwram 0x03000000 : AT(LOADADDR(.low)+SIZEOF(.low)) {
    __ram = .;
    *(.iwram .iwram.*)
    *(.data .data.*)
    . = ALIGN(4);
    __loaded = .;
  }
  __source = LOADADDR(.iwram);
  .bss (NOLOAD) : {
    *(.bss .bss.* COMMON)
    . = ALIGN(4);
    __zero_end = .;
  }
  .bank 0x09ba0000 : { KEEP(*(.steel_bank)) }
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) }
  ASSERT(__source + SIZEOF(.iwram) <= 0x09800000, "low bank reached EP1")
  ASSERT(__zero_end <= 0x03006000, "less than 8 KiB stack/BIOS space")
  ASSERT(__work_end <= 0x02031000, "Danny EWRAM budget exceeded")
  ASSERT(SIZEOF(.bank) <= 0x460000, "cartridge exceeds 32 MiB")
}
