"""Link the full Danny Steel campaign as a second ARM program on the EP9 cart.

The source is the public playable project, pinned independently of BORE.
Patch temporary copies only. Neither a standalone ROM nor footage is an input.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import struct

REVISION = '9caad54e7d897fc0c9dc544f029476c9abdabaaf'
SPAN = (0x1113000, 0x1800000)
HIGH = 0x1ba0000
HERE = Path(__file__).resolve().parent
LINK = HERE/'danny'


def edit(path, old, new):
    data = path.read_text()
    if data.count(old) != 1:
        raise ValueError(f'Unexpected source layout in {path.name}: {old}')
    path.write_text(data.replace(old, new))


def adapt(d):
    play = d/'src/play.c'
    edit(play, 'static volatile u8 *const save_ram = (volatile u8 *)0x0E000000;\n'
         'const char story_sram_id[] __attribute__((used)) = "SRAM_V113";',
         'extern unsigned char danny_ram[800];\n#define save_ram danny_ram\n'
         'extern void danny_checkpoint(void);\n'
         '_Static_assert(CITY_TOUR_OFFSET+CITY_TOUR_LEN*2<=sizeof danny_ram,"save range");')
    edit(play, '    /* The global layout cursor intentionally survives deleting a save. */',
         '    danny_checkpoint(); /* Erase only this Danny file. */')
    edit(play, '    game.dirty=0;\n}\nstatic void draw_hidden',
         '    danny_checkpoint();\n    game.dirty=0;\n}\nstatic void draw_hidden')

    # A guest ride uses a real platform on the current story map. No
    # extra battery record or city tile is needed. Original menu entry
    # stays available for deliberate slot selection and the complete film.
    for name in ('station.h','link.h'):
        shutil.copyfile(LINK/name,d/'src'/name)
    edit(play,'static Story game;', '''#define STEEL_RIDER
#include "station.h"
extern int danny_direct(void);
extern void danny_return(void) __attribute__((noreturn));
static Story game;''')
    edit(play,'    story_draw_init();', '''    if(danny_direct() && !game.ended && !game.life_stage &&
       !game.rescue_stage && !game.scene && !game.activity &&
       (game.cinema==CINE_OPEN || game.cinema==CINE_NONE)){
        /* Enter on the street, only dismiss the introductory greeting. */
        game.cinema=CINE_NONE; game.dialogue=0; game.page=0; game.cinema_frame=0;
    }
    story_draw_init();''')
    edit(play,'    story_tick(&game,keys);','''    if((keys&4) && !(game.old_keys&4) &&
       last_tram_free(&game) && last_tram_near(&game)){
        frame_runtime_stop();
        write_save();
        danny_return();
    }
    story_tick(&game,keys);''')
    iso=d/'src/hd_isometric.c'
    edit(iso, 'void hd_isometric_draw(uint8_t *p,const Story *s,unsigned tick){',
         '''#define STEEL_ISOMETRIC
#include "station.h"
void hd_isometric_draw(uint8_t *p,const Story *s,unsigned tick){
 int tram_x=20,tram_y=11;
 story_world_place(&tram_x,&tram_y);
 int tape_x=-1,tape_y=-1;
 int show_tape=pier_target(&tape_x,&tape_y);''')
    edit(iso,'   if(wx==lx&&wy==ly)lamp(p,sx,sy,tick);',
         '''   if(wx==lx&&wy==ly)lamp(p,sx,sy,tick);
   if(show_tape&&wx==tape_x&&wy==tape_y)pier_cassette(p,sx+16,sy+9,tick);
   if(wx==tram_x && wy==tram_y){
    pier_guest(p,sx-5,sy+13,tick);
    last_tram_sign(p,sx+30,sy+10,tick);
   }''')
    world=d/'src/hd_world.c'
    edit(world,'void hd_world_draw(uint8_t *p,const Story *s,unsigned frame){',
         '''#define STEEL_STREET
#include "station.h"
void hd_world_draw(uint8_t *p,const Story *s,unsigned frame){''')
    edit(world,' heading(p,s);',' heading(p,s);\n last_tram_hud(p,s);')

    # Stamp only a new event, never an already completed save or an
    # unconfirmed job. The ticket is transient and belongs to this trip.
    edit(play, '    story_tick(&game,keys);', '''    unsigned home_before=game.flags&STORY_HOME;
    unsigned shift_before=game.daily_mask&STORY_DAY_SHIFT;
    story_tick(&game,keys);
    pier_tick(&game);
    if((!home_before&&(game.flags&STORY_HOME))||
       (!shift_before&&(game.daily_mask&STORY_DAY_SHIFT))){
        extern void danny_stamp(void);
        danny_stamp();
    }''')

    # End credits preserve their original timing. START on a direct
    # ride saves the ending and goes straight back to the pier.
    edit(play, 'write_save();music_set_cue(MUSIC_CUE_TITLE);',
         '''write_save();
        if(game.ended&&danny_direct()){
            STEEL_TRANSFER->ending=game.ending;
            danny_return();
        }
        music_set_cue(MUSIC_CUE_TITLE);''')
    ending=d/'src/hd_ending.c'
    edit(ending,'  hd_text(p,10,143,"START / RETURN TO MENU",HD_PAPER,1,1);',
         '''  extern int danny_direct(void);
  hd_text(p,10,143,danny_direct()?"START / TRAM TO JO":"START / RETURN TO MENU",HD_PAPER,1,1);''')

    main = d/'src/main.c'
    edit(main, 'static s16 sin_lut[256];', 'static s16 sin_lut[256] __attribute__((section(".ewram")));')
    edit(main, '    logo_play();', '    extern int danny_full_intro(void);\n    if(danny_full_intro()) logo_play();')
    edit(main, '    intro_play();', '    if(danny_full_intro()) intro_play();\n    else {intro_reload_title();music_start();}')
    edit(main, '    title_setup();\n    int in_vblank = 0;', '''    extern int danny_direct(void);
    if(danny_direct()){
        /* Slot A first. Never replace a valid story just to travel. */
        int slot=!play_slot_valid(0) && play_slot_valid(1);
        in_game=1;
        play_enter(1,slot);
    }else title_setup();
    int in_vblank = 0;''')
    ink = d/'src/hd_menu.c'
    edit(ink, 'D-PAD CHOOSE  A/START OPEN  B TITLE', 'D-PAD   A OPEN   B TITLE   SELECT TRAM')
    edit(ink, 'hd_text(p,179,26,"SIDE A / 01",HD_STONE_LIT,1,0);',
         'if(page)hd_text(p,179,26,"SIDE A / 01",HD_STONE_LIT,1,0);')
    menu = d/'src/menu.c'
    edit(menu, ' volatile u32 *dest=', ''' extern void danny_footer(unsigned char *);
 if(!level)danny_footer((unsigned char *)hd_shared_frame);
 volatile u32 *dest=''')
    edit(menu, ' int k=(int)~REG_KEYINPUT;', ''' int k=(int)~REG_KEYINPUT;
 if(!level && state==M_IDLE && (k&4)){
    extern void danny_return(void);
    danny_return();
 }''')

    # Keep the complete film and arena. Prebake opponents, every settled
    # player stance and action, and the guard poses Danny passes through on a
    # sidestep or a knockback step. Those in-between poses were painted live,
    # which made every sidestep drop frames. The Park Shed ring keeps its
    # settled stances and close-range attacks; without them the ring ran at
    # about 11 frames a second. Attacks thrown mid-step and the ring's
    # sidestep and far-range poses still use the native painters, which
    # handle a cache miss.
    exporter = d/'tools/build_fighter_cache.c'
    edit(exporter, '   int x=brawl_lateral', '   if(ring&&from!=lane)continue;\n   int x=brawl_lateral')
    edit(exporter, '    int z=brawl_depth', '    if(dep&&(ring||from!=lane))continue;\n    int z=brawl_depth')
    edit(exporter, ' if((!planted&&!settled)||(ring&&!settled))return;',
         ' if((!planted&&!settled)||(ring&&!settled))return;\n'
         ' if(ring&&z!=BRAWL_CLOSE)return; /* Ring attacks land from close range. */')
    edit(exporter, ' if(ring&&!settled&&!planted)return;',
         ' if(gx)return; /* Sidestep frames keep only the guard poses. */\n'
         ' if(ring&&!settled&&!planted)return;')
    edit(exporter, ' if((!planted&&!settled)||(ring&&!settled))return;',
         ' if(!settled)return; /* Knockback steps keep guard and recoil only. */\n'
         ' if((!planted&&!settled)||(ring&&!settled))return;')


def build(source, d, storage=HERE/'danny_store.c'):
    source = Path(source).resolve()
    def run(*args):
        subprocess.run(args, cwd=d, check=True)
    rev = subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()
    if rev != REVISION:
        raise ValueError(f'Danny source must be {REVISION}')
    subprocess.run(['git','diff','--exit-code','--quiet','HEAD','--','src','assets','tools'],
                   cwd=source,check=True)
    for name in ('src','tools','assets'):
        shutil.copytree(source/name, d/name)
    adapt(d)
    for tool in ('potheads','arena','fighter'):
        run('sh', f'tools/build_{tool}_cache.sh')
    # Only the ARM compile sees the freestanding string declarations.
    (d/'string.h').write_text('#define memcpy __builtin_memcpy\n#define memset __builtin_memset\n'
                              '#define strlen __builtin_strlen\n')
    for name in ('arena','fighter'):
        edit(d/f'tools/{name}_cache_blob.S',f'.rodata.{name}_cache','.steel_bank')
    flags = ['-mcpu=arm7tdmi','-mthumb','-mthumb-interwork','-O2','-std=gnu11',
             '-ffreestanding','-fno-strict-aliasing','-fno-unwind-tables',
             '-fno-tree-loop-distribute-patterns','-fno-ipa-ra','-nostdlib',
             '-Isrc','-I.','-DDANNY_OPENING_CACHE','-DDANNY_ARENA_CACHE','-DDANNY_FIGHTER_CACHE']
    modules = sorted(str(p.relative_to(d)) for p in (d/'src').glob('*.c'))
    run('arm-none-eabi-gcc',*flags,*modules,'tools/potheads_cache_blob.S',
        'tools/arena_cache_blob.S','tools/fighter_cache_blob.S',LINK/'runtime.c',storage,
        '-Wl,-T,'+str(LINK/'link.ld')+',-Map,danny.map','-o','danny.elf','-lgcc')
    run('arm-none-eabi-size','-A','danny.elf')
    run('arm-none-eabi-objcopy','-O','binary','-j','.low','-j','.iwram','danny.elf','low.bin')
    run('arm-none-eabi-objcopy','-O','binary','-j','.bank','danny.elf','high.bin')
    lo,hi = [(d/(tag+'.bin')).read_bytes() for tag in ('low','high')]
    assert lo[:4]==b'DSB1' and len(lo)<=SPAN[1]-SPAN[0] and 0<len(hi)<=0x2000000-HIGH
    assert struct.unpack_from('<I',lo,4)[0]==0x08000009+SPAN[0]
    return lo,hi


def install(rom, source):
    a,b=SPAN
    assert rom[a:b]==b'\xff'*(b-a) and len(rom)<=HIGH
    with TemporaryDirectory() as tmp:
        lo,hi=build(source,Path(tmp))
    rom[a:a+len(lo)]=lo
    rom.extend(b'\xff'*(HIGH-len(rom)))
    rom.extend(hi)
    return dict(danny_low_bytes=len(lo), danny_high_bytes=len(hi))
