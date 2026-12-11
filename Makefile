# Needs devkitARM (arm-none-eabi-gcc + gbafix). Paths are set below so PATH does not matter.
DEVKITPRO ?= /opt/devkitpro
DEVKITARM ?= $(DEVKITPRO)/devkitARM
export PATH := $(DEVKITARM)/bin:$(DEVKITPRO)/tools/bin:$(PATH)

TARGET  := bore
CC      := arm-none-eabi-gcc
OBJCOPY := arm-none-eabi-objcopy
ARCH    := -mthumb -mthumb-interwork
OBJDUMP := arm-none-eabi-objdump
CFLAGS  := $(ARCH) -O2 -Wall -fno-strict-aliasing -ffunction-sections -fdata-sections -mcpu=arm7tdmi -mtune=arm7tdmi -fomit-frame-pointer -fno-unwind-tables -fno-asynchronous-unwind-tables
LDFLAGS := -specs=tools/bore.specs $(ARCH)   # devkitARM's gba.specs, with tools/bore.ld: its linker script with the IWRAM overlays working
STACK_EWRAM := 8192                       # the stack sits in the top of EWRAM (main.c: main() stub); statics must stay below it
EWRAM_STATIC_MAX := $(shell echo $$((262144-8192)))
IWRAM_MAX ?= 32512   # 32768 minus the top 256 B the BIOS uses; .bss + .data + .iwram must fit below (override: make IWRAM_MAX=n)

all: $(TARGET).gba

$(TARGET).elf: source/main.c source/logo.c $(wildcard source/*.h) $(wildcard source/sfx/*.adp) $(wildcard source/music/*.adp) $(wildcard source/music/*.bin) $(wildcard source/art/*.lz) tools/install_winner_koala.py tools/winner_koala.xm.xz tools/winner_note_gate.py tools/winner_flute_gates.b64 tools/winner_voice.py tools/corporations/digital/vocals.adp tools/corporations/digital.json tools/duckcover_remix.py tools/duckcover_vocal_pass.py
	python3 tools/install_winner_koala.py
	python3 tools/duckcover_remix.py
	python3 tools/make_packs.py ld   # the expansion packs' slots (source/packslots.h for the game, tools/packs.ld INCLUDEd by tools/bore.ld)
	$(CC) $(CFLAGS) -c source/main.c -o main.o
	$(CC) $(CFLAGS) -c source/logo.c -o logo.o
	sh tools/bss2ewram.sh $(OBJDUMP) $(OBJCOPY) main.o   # statics no IWRAM code touches go to EWRAM: IWRAM is kept for the fast code and its data
	$(CC) main.o logo.o $(LDFLAGS) -o $@
	@arm-none-eabi-size -A $@ | awk -v lim=$(EWRAM_STATIC_MAX) '$$1==".sbss"||$$1==".ewram"{e+=$$2} END{ if(e>lim){ printf("ERROR: EWRAM statics %d B > %d B: the top %d KB of EWRAM is the stack (see main.c)\n",e,lim,$(STACK_EWRAM)/1024); exit 1 } }'
	@arm-none-eabi-size -A $@ | awk -v lim=$(IWRAM_MAX) '$$1==".bss"||$$1==".data"||$$1==".iwram"{i+=$$2} $$1~/^\.iwram[0-9]$$/{ if($$2>o) o=$$2 } END{ i+=o; printf("IWRAM: %d B used of %d (%d B free; overlays %d B)\n",i,lim,lim-i,o); if(i>lim){ printf("ERROR: IWRAM %d B > %d B: new code must not be IWRAM_*, new statics need EWRAM_BSS\n",i,lim); exit 1 } }'
	@sh tools/budget.sh $@   # EWRAM, IWRAM and the base game's ROM against their limits: a NOTE above 92% / 95%, an ERROR if the base game runs into the packs' slots (tools/budget.sh)

# bore.gba is the WHOLE game, every expansion pack in. bore-base.gba is the base game alone (every pack's slot blank) and packs/ holds one
# BPS patch per pack: they go onto bore-base.gba in any order, alone or together, and all six give bore.gba byte for byte
.DELETE_ON_ERROR:   # (a failed split must not leave a half-made bore.gba behind)
$(TARGET).gba: $(TARGET).elf
	$(OBJCOPY) -O binary --gap-fill 0xff $< $@
	gbafix $@ -tBORE
	NM=arm-none-eabi-nm python3 tools/make_packs.py split $< $@ $(TARGET)-base.gba packs


# Experimental source-linked Last Tram. This is NOT the pinned December 9
# EP4–9 BPS set; the seven native pack slots retain their original content.
# Separate filenames and objects keep the normal GBA and preview builds intact.
.PHONY: native-ep9
native-ep9: bore-native-ep9.gba
bore-native-ep9.elf: source/main.c source/logo.c $(wildcard source/*.h) $(wildcard tools/pack_updates/ep9*.h) tools/pack_updates/ep9.c tools/pack_updates/ep9_city.py tools/pack_updates/night_shift.c tools/pack_updates/rooms.h tools/pack_updates/resident_look.h $(wildcard source/sfx/*.adp) $(wildcard source/music/*.adp) $(wildcard source/music/*.bin) $(wildcard source/art/*.lz) tools/install_winner_koala.py tools/winner_koala.xm.xz tools/winner_note_gate.py tools/winner_flute_gates.b64 tools/winner_voice.py tools/corporations/digital/vocals.adp tools/corporations/digital.json tools/duckcover_remix.py tools/duckcover_vocal_pass.py
	python3 tools/install_winner_koala.py
	python3 tools/duckcover_remix.py
	python3 tools/make_packs.py ld
	mkdir -p build/native-ep9
	PYTHONPATH=tools python3 -c "from pathlib import Path; from pack_updates.ep9_city import write; write(Path('build/native-ep9/coast.h'),perspective=True)"
	$(CC) $(CFLAGS) -DBORE_NATIVE_EP9 -c source/main.c -o main-native-ep9.o
	$(CC) $(CFLAGS) -c source/logo.c -o logo.o
	$(CC) $(CFLAGS) -DBORE_RESIDENT_TRIP -DBORE_LINKED_TRIP -Ibuild/native-ep9 -c tools/pack_updates/ep9.c -o native-ep9.o
	$(CC) $(CFLAGS) -DBORE_LINKED_NIGHT -c tools/pack_updates/night_shift.c -o native-night.o
	sh tools/bss2ewram.sh $(OBJDUMP) $(OBJCOPY) main-native-ep9.o
	$(CC) main-native-ep9.o logo.o native-ep9.o native-night.o $(LDFLAGS) -o $@
	@sh tools/budget.sh $@
	@arm-none-eabi-size -A $@ | awk -v lim=$(EWRAM_STATIC_MAX) '$$1==".sbss"||$$1==".ewram"{e+=$$2} END{ if(e>lim){printf("EP9 EWRAM overflow: %d > %d\n",e,lim);exit 1} }'
	@arm-none-eabi-size -A $@ | awk -v lim=$(IWRAM_MAX) '$1==".bss"||$1==".data"||$1==".iwram"{i+=$2} $1~/^\.iwram[0-9]$/{if($2>o)o=$2} END{if(i+o>lim){printf("EP9 IWRAM overflow: %d > %d\n",i+o,lim);exit 1} }'
bore-native-ep9.gba: bore-native-ep9.elf
	$(OBJCOPY) -O binary --gap-fill 0xff $< $@
	gbafix $@ -tBORE
	NM=arm-none-eabi-nm python3 tools/make_packs.py split $< $@ bore-native-ep9-base.gba build/native-ep9/packs
	python3 tools/verify_bore1_current_gba.py --elf $< $@ bore-native-ep9-base.gba

# THE CREATOR DEMO (source/ccdemo.h): the same game built with -DCC_DEMO, only the creature creator, a gallery and share codes
creator: $(TARGET)-creator.gba
$(TARGET)-creator.elf: source/main.c source/logo.c $(wildcard source/*.h) $(wildcard source/sfx/*.adp) $(wildcard source/music/*.adp) $(wildcard source/music/*.bin) $(wildcard source/art/*.lz) tools/install_winner_koala.py tools/winner_koala.xm.xz tools/winner_note_gate.py tools/winner_flute_gates.b64 tools/winner_voice.py tools/corporations/digital/vocals.adp tools/corporations/digital.json tools/duckcover_remix.py tools/duckcover_vocal_pass.py
	python3 tools/install_winner_koala.py
	python3 tools/duckcover_remix.py
	python3 tools/make_packs.py ld
	$(CC) $(CFLAGS) -DCC_DEMO -c source/main.c -o main-cc.o
	$(CC) $(CFLAGS) -c source/logo.c -o logo.o
	sh tools/bss2ewram.sh $(OBJDUMP) $(OBJCOPY) main-cc.o
	$(CC) main-cc.o logo.o $(LDFLAGS) -o $@
	@arm-none-eabi-size -A $@ | awk -v lim=$(EWRAM_STATIC_MAX) '$$1==".sbss"||$$1==".ewram"{e+=$$2} END{ if(e>lim){ printf("ERROR: EWRAM statics %d B > %d B\n",e,lim); exit 1 } }'
	@arm-none-eabi-size -A $@ | awk -v lim=$(IWRAM_MAX) '$$1==".bss"||$$1==".data"||$$1==".iwram"{i+=$$2} $$1~/^\.iwram[0-9]$$/{ if($$2>o) o=$$2 } END{ i+=o; if(i>lim){ printf("ERROR: IWRAM %d B > %d B\n",i,lim); exit 1 } }'
$(TARGET)-creator.gba: $(TARGET)-creator.elf
	$(OBJCOPY) -O binary --wildcard -R '.xp*' $< $@   # (the demo never plays a pack: their slots stay out of its ROM)
	gbafix $@ -tBORECREATOR

# Direct-play film reel for frame-by-frame emulator review. Scene 4 is Missy's
# hospital awakening (CS_PREVIEW=4 => csPlay(3)); does not modify normal ROM.
# Use e.g. "make clean && make preview-missy CS_PREVIEW_SCENE=11" for Route 9.
CS_PREVIEW_SCENE ?= 4
preview-missy: bore-missy-preview.gba
bore-missy-preview.elf: source/main.c source/logo.c $(wildcard source/*.h) $(wildcard source/sfx/*.adp) $(wildcard source/music/*.adp) $(wildcard source/music/*.bin) $(wildcard source/art/*.lz) tools/install_winner_koala.py tools/winner_koala.xm.xz tools/winner_note_gate.py tools/winner_flute_gates.b64 tools/winner_voice.py tools/corporations/digital/vocals.adp tools/corporations/digital.json tools/duckcover_remix.py tools/duckcover_vocal_pass.py
	python3 tools/install_winner_koala.py
	python3 tools/duckcover_remix.py
	python3 tools/make_packs.py ld
	$(CC) $(CFLAGS) -DCS_PREVIEW=$(CS_PREVIEW_SCENE) -c source/main.c -o main-missy-preview.o
	$(CC) $(CFLAGS) -c source/logo.c -o logo.o
	sh tools/bss2ewram.sh $(OBJDUMP) $(OBJCOPY) main-missy-preview.o
	$(CC) main-missy-preview.o logo.o $(LDFLAGS) -o $@
	@sh tools/budget.sh $@
bore-missy-preview.gba: bore-missy-preview.elf
	$(OBJCOPY) -O binary --wildcard -R '.xp*' $< $@
	gbafix $@ -tMISSYWARD

# Direct-play awakening cutscene. The normal game is never built with this.
preview-missy-awake: bore-missy-awake.gba
bore-missy-awake.elf: source/main.c source/logo.c $(wildcard source/*.h) $(wildcard source/sfx/*.adp) $(wildcard source/music/*.adp) $(wildcard source/music/*.bin) $(wildcard source/art/*.lz) tools/install_winner_koala.py tools/winner_koala.xm.xz tools/winner_note_gate.py tools/winner_flute_gates.b64 tools/winner_voice.py tools/corporations/digital/vocals.adp tools/corporations/digital.json tools/duckcover_remix.py tools/duckcover_vocal_pass.py
	python3 tools/install_winner_koala.py
	python3 tools/duckcover_remix.py
	python3 tools/make_packs.py ld
	$(CC) $(CFLAGS) -DCS_PREVIEW=4 -DCS_PREVIEW_BEAT=16 -c source/main.c -o main-missy-awake.o
	$(CC) $(CFLAGS) -c source/logo.c -o logo.o
	sh tools/bss2ewram.sh $(OBJDUMP) $(OBJCOPY) main-missy-awake.o
	$(CC) main-missy-awake.o logo.o $(LDFLAGS) -o $@
	@sh tools/budget.sh $@
bore-missy-awake.gba: bore-missy-awake.elf
	$(OBJCOPY) -O binary --wildcard -R '.xp*' $< $@
	gbafix $@ -tMISSYAWAKE

clean:
	rm -f $(TARGET).elf $(TARGET).gba $(TARGET)-base.gba main.o logo.o $(TARGET)-creator.elf $(TARGET)-creator.gba main-cc.o bore-missy-preview.elf bore-missy-preview.gba main-missy-preview.o bore-missy-awake.gba bore-missy-awake.elf main-missy-awake.o; rm -rf packs; rm -f bore-native-ep9.elf bore-native-ep9.gba bore-native-ep9-base.gba main-native-ep9.o native-ep9.o native-night.o; rm -rf build/native-ep9

# Memory report: EWRAM = .sbss (+ .ewram), IWRAM = .bss + .data + .iwram (the stack gets what is left of it), ROM = the .gba file.
# Prints a table (and appends it to the GitHub job summary when run in Actions).
size: $(TARGET).elf $(TARGET).gba
	@arm-none-eabi-size -A $(TARGET).elf | awk -v rom=$$(stat -c %s $(TARGET).gba) '\
	  $$1==".sbss"||$$1==".ewram"{e+=$$2} $$1==".bss"||$$1==".data"||$$1==".iwram"{i+=$$2} $$1~/^\.iwram[0-9]$$/{ if($$2>o) o=$$2 } \
	  END{ i+=o; printf("| memory | used | of | free |\n|---|---|---|---|\n"); \
	       printf("| EWRAM | %d B (%.1f%%) | 262144 | %d B |\n",e,e*100/262144,262144-e); \
	       printf("| IWRAM (before stack) | %d B (%.1f%%) | 32768 | %d B |\n",i,i*100/32768,32768-i); \
	       printf("| ROM | %d B (%.1f%%) | 33554432 | %d B |\n",rom,rom*100/33554432,33554432-rom) }' | tee mem-report.md
	@if [ -n "$$GITHUB_STEP_SUMMARY" ]; then { echo "### GBA memory"; cat mem-report.md; echo; echo '<details><summary>biggest EWRAM/IWRAM symbols</summary>'; echo; echo '```'; arm-none-eabi-nm -S --size-sort -r $(TARGET).elf | head -25; echo '```'; echo '</details>'; } >> "$$GITHUB_STEP_SUMMARY"; fi
.PHONY: all clean size creator preview-missy preview-missy-awake
