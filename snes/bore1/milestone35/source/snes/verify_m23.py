import hashlib,json,struct,sys
from pathlib import Path
import build_milestone23 as b,build_milestone11 as old
import test_m16_town as town,test_m16_bounds as bounds
import test_m13_editor as editor,test_m14_renderer as renderer,test_m15_motion_lighting as motion
import test_milestone12 as iso,test_iso_camera as cam,test_milestone11 as m11,test_milestone10 as m10,test_milestone9 as m9,test_m9_clinic as clinic,test_milestone6 as m6,test_milestone7 as m7
from test_milestone4 import CASH,PACK,FAMILY,SCENE,PX,PY,ENX,ENY,REST,FOOD,CHAP,TASK
from test_milestone6 import Machine
from m21_art import encode,banks
from iso_art import WORD_BASE
import test_m17_materials as materials,test_m18_voxel as voxel,test_m19_hud as hud
import fixture_art,town_art,light_palettes
from gba_furniture_art import LEGACY_PHASES as PHASE_PALETTES
import test_m20_fidelity as furniture
import test_m21_expansion as community,test_m22_appearance as appearance
import gba_materials as gm
import test_m22_venue_art as venue_art
import test_m23_interface as interface

def material_test():
    # Compare actual loaded tile bytes against the new material generator, not M20 geometry.
    old=gm.encode
    try:
        gm.encode=encode
        return materials.test(b)
    finally:gm.encode=old
from gba_furniture_art import object_tiles
fixture_art.object_tiles=object_tiles
from build_milestone18 import town_tiles
town_art.town_tiles=town_tiles
light_palettes.PHASE_PALETTES=PHASE_PALETTES

def verify_geometry():
    rom,labels=b.build();c=Machine(rom,labels,apu=False);c.run_to_frame();n=0
    for scene in range(6):
        for view in range(4):
            c.mem[SCENE]=scene;c.mem[98]=view;c.stack.append(labels['frame']);c.pc=labels['draw_scene'];c.run_to_frame()
            words,art,count,_=encode(scene,view,3)
            assert tuple(c.vram[7*32:22*32])==words,(scene,view,'map')
            assert struct.pack('<%dH'%(len(art)//2),*c.vram[WORD_BASE:WORD_BASE+len(art)//2])==art,(scene,view,'graphics')
            assert all(128<=word&1023<128+count for word in words)
            assert c.io[0x4304]==0 and c.io[0x2100]==128
            assert len(art)<=6528
            n+=1
    # Actual OAM ordering: closer feet have lower sprite index, for every angle.
    c.mem[SCENE]=2
    for v in range(4):
        c.mem[98]=v
        for a,z in [((15,14),(16,15)),((16,15),(15,14))]:
            c.mem[PX],c.mem[PY]=a;c.mem[ENX],c.mem[ENY]=z;c.stack.append(labels['frame']);c.pc=labels['sprite'];c.run_to_frame()
            pa,ra=cam.expected(v,*a),cam.expected(v,*z);front=pa[1]>=ra[1]
            assert (c.oam[2] in (96,98))==front and cam.actor(c,(96,98))==pa and cam.actor(c,(100,))==ra
    c.mem[SCENE]=0;c.mem[98]=0;c.mem[PX]=15;c.mem[PY]=15;c.mem[24]=0;c.mem[94]=0;c.mem[82]=0;c.io[0x2100]=15;c.dma_count=0;c.dma_lengths=[]
    for _ in range(3):c.frame(0x100)
    assert all(0<n<=64 for n in c.dma_lengths),'movement must not upload any scene tiles'
    return dict(modeled_frames=c.frames,cpu_instructions=c.instructions,verified_scene_views=n,largest_geometry_dma=max(banks(3)[2]),actor_order_passed=True)

def reach_and_clinic():
    rom,labels=b.build();c=Machine(rom,labels,apu=False);c.run_to_frame()
    c.mem[FOOD]=2;c.use_at(8,9);assert c.mem[FOOD]==2 and c.mem[TASK]==0
    for x,y in [(6,10),(8,10),(7,9),(7,11),(7,10)]:
        c.mem[FOOD]=1;c.use_at(x,y);assert c.mem[FOOD]==8
    c.use_at(14,19);assert c.mem[SCENE]==1
    c.mem[CASH]=12;c.mem[REST]=1;c.mem[6]=2;c.use_at(14,10);assert (c.mem[CASH],c.mem[REST],c.mem[6])==(7,8,8)
    assert c.text(1,27,30).strip()=='CLINIC / REST AND WASH REFILL'
    c.mem[CASH]=4;c.mem[REST]=2;c.mem[6]=3;c.use_at(15,11);assert (c.mem[CASH],c.mem[REST],c.mem[6])==(4,2,3)
    assert c.text(1,27,30).strip()=='CLINIC COSTS 5 JENES';c.use_at(14,11);assert c.text(1,27,30).strip()=='NO ACTION IN REACH'
    c.use_at(15,18);assert c.mem[SCENE]==0
    c.use_at(24,11);assert c.mem[REST]==8
    return dict(modeled_frames=c.frames,cpu_instructions=c.instructions,passed=['cardinal reach','diagonal rejection','adjacent travel','clinic price and need recovery','insufficient funds','return home','bed reach'])

def saves():
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame();c.taps(0x4000,12);assert c.mem[FAMILY]==8;c.taps(0x8000,12);assert c.mem[FAMILY]==1
    seen=[]
    for _ in range(5):
        seen.append(c.mem[PACK]);c.taps(0x40);seen.append(c.mem[PACK]);c.taps(0x40);c.taps(0x2000)
    assert set(seen)==set(range(8)) and c.mem[PACK]==0
    c.mem[CASH]=34;c.taps(0x1000);c.mem[CASH]=51;c.taps(0x1000);s=bytes(c.sram)
    d=Machine(rom,l,s,apu=False);d.run_to_frame();assert d.mem[CASH]==51
    bad=bytearray(s);idx=bad[0x100]&1;bad[0x110+idx*64+1]^=0x80
    e=Machine(rom,l,bad,apu=False);e.run_to_frame();assert e.mem[CASH]==34
    return dict(modeled_frames=sum(x.frames for x in (c,d,e)),cpu_instructions=sum(x.instructions for x in (c,d,e)))

def main():
    results=[]
    def run(n,fn):
        r=fn();results.append(dict(name=n,result=r));print(n,'PASS',flush=True)
    def titles():
        c=m9.test_titles(b);return dict(modeled_frames=c.frames,cpu_instructions=c.instructions)
    b.build()
    run('Native pause/options, selective updates, saves and new HUD',lambda:interface.test(b))
    run('Compact venue pictograms / all four directions',venue_art.test)
    run('New community services, HUD and relocated mission text',lambda:community.test(b))
    run('Six appearance presets, SRAM and camera transfers',lambda:appearance.test(b))
    run('Original GBA furniture art / native palettes / 264 home cells',lambda:furniture.test(b))
    run('GBA HUD theme and independent dirty caches',lambda:hud.test(b))
    run('GBA material palettes / 24 native scene maps',material_test)
    run('GBA voxel art / 4 camera views / cached uploads',lambda:voxel.test(b))
    run('Town art bounds / 264 collision cells / scanline limits',lambda:bounds.test(b))
    run('Town live objects / collision / hints',lambda:town.test(b))
    run('Smooth player and rival motion / four CGRAM lighting phases',lambda:motion.test(b))
    run('Live room editor, collision, save and cancel',lambda:editor.test(b))
    run('Seven-object native queue / OBJ page / size bits',lambda:renderer.test(b))
    run('24 PPU scene views / exact tile bytes / OAM depth',verify_geometry)
    run('Four-camera controls / 1056 projected positions',lambda:cam.test(b))
    run('Six-scene projection and travel',lambda:iso.test(b))
    run('M11 pacing, saved timing modes, legacy and corrupted save',lambda:m11.test(b))
    run('M10 independent need timers and midnight',lambda:m10.test(b))
    run('58 mission titles',titles)
    run('clinic and adjacent interactions',reach_and_clinic)
    run('gameplay and HUD',lambda:m6.test(b))
    run('save fallback and family',saves)
    run('four native audio uploads and combat',lambda:m7.test(b))
    rom,l=b.build();assert rom==Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'SNES'/'BORE1_SNES_Milestone23_Interface.sfc').read_bytes();assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    oldrom,_=old.build();assert rom[0x8000:0x48000]==oldrom[0x8000:0x48000]
    report=dict(sha256=hashlib.sha256(rom).hexdigest(),suites=results,modeled_frames=sum(r['result'].get('modeled_frames',r['result'].get('frames',0)) for r in results),cpu_instructions=sum(r['result'].get('cpu_instructions',r['result'].get('instructions',0)) for r in results),limitations='Modeled 65816 CPU, DMA, SRAM, OAM and IPL; not full-system emulator or hardware. Precompiled structural scene geometry, dynamic home and town foreground objects and a two-object placement editor. New wall textures are precompiled; activities use floor pads, not fully built venue interiors. Six saved color presets, not the full GBA creator. Full GBA building editor/world geometry and arbitrary 3D camera are not ported.')
    Path('m23_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='suites'},indent=2))
if __name__=='__main__':main()
