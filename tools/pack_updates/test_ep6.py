"""Exercise the patched EP6 rows with the real C realm simulation.

Inputs are an in-memory full GBA or a base with the upgraded EP6 installed.
Compile the existing kingdom test fixtures in a temp directory. The stock
campaign fixture previously issued ksRoadSet directly to cells on the river,
which the player's movement and ROAD controls cannot do.
"""
import os
from pathlib import Path
import re
import subprocess
import tempfile

TOOLS = Path(__file__).resolve().parents[1]

CONTROLS = r"""
#define main original_giant_test
#include "test_kinggiant.c"
#undef main
int main(void) {
    const int dir[][2]={{1,0},{0,1},{-1,0},{0,-1}};
    for(int a=0;a<4;a++) for(int sp=1;sp<=7;sp++){
        if(fresh(1,13)!=KSE_OK) return 1;
        int d=S.dim, c=d/2, dx=dir[a][0], dy=dir[a][1], ii=(c+dy)*d+c+dx;
        memset(cells,KT_GRASS,d*d);
        cells[ii]=KT_WATER;
        if(ksInit(&S,&R,B,cells)!=KSE_OK) return 2;
        ksGift(&S,G_CUT,12);
        KHand h={KHM_ROAD};
        KGiant g;
        kgSpawn(&g,&S);
        for(int j=0;j<28;j++){
            kgMove(&g,&S,dx,dy,sp);
            int x=kgCx(&g), y=kgCy(&g);
            if(!ksIsRoad(&S,y*d+x)) khAct(&h,&S,x,y);
            if(cells[ii]!=KT_WATER || x!=c || y!=c) return 3;
        }
        // Positive control. Bypassing the cursor can always build a bridge here.
        if(khAct(&h,&S,c+dx,c+dy)!=KHR_ROAD || cells[ii]!=KT_BRIDGE) return 4;
    }
    return 0;
}
"""

# Deserialize the original ARM layout rather than recompiling kingmis.h for
# the host. Pointer fields are cartridge addresses, never host pointers.
LOAD = r"""
int main(void){
    FILE *f=fopen("missions.bin","rb");
    if(!f || fread(xmKing,404,16,f)!=16) return 42;
    fclose(f);
    CHECK(xmKing[7].t[0].k==QK_KGOOD && xmKing[7].t[0].a==G_CUT && xmKing[7].t[0].n==4,"M8 landing");
    CHECK(xmKing[8].t[2].k==QK_KROAD && xmKing[8].t[2].n==36,"M9 castle roads");
    CHECK(xmKing[11].t[1].k==QK_KGOOD && xmKing[11].t[1].a==G_CLOTH && xmKing[11].t[1].n==12,"M12 sails");
    CHECK(xmKing[11].t[2].k==QK_KDELIV && xmKing[11].t[2].n==60,"M12 cargo");
    CHECK(xmKing[8].pay==65 && xmKing[11].pay==75 && xmKing[13].pay==85,"campaign rewards");
    for(int ch=0;ch<16;ch++) for(int t=0;t<3;t++){
        CHECK(xmKing[ch].t[t].k!=QK_KBRIDGE,"no required water placement");
        CHECK(xmKing[ch].t[t].k && xmKing[ch].t[t].n,"missing task");
    }
"""


def _campaign():
    fixture = (TOOLS / 'test_kingmis.c').read_text()
    changes = [
        ('u8 ar; const char*in,*out;', 'u8 ar; uint32_t in,out;'),
        ('#include "../source/kingmis.h"',
         'static XMs xmKing[16];\n_Static_assert(sizeof(XMs)==404, "ROM stride");'),
        ('int main(void){', LOAD),
        # A player returning at chapter 12 cannot count any prior loads.
        # Reset both the counter and this tick's copy before checking goals.
        ('case 11: break;', 'case 11: S.delivered=0; v[EXK_DELIV]=0; break;'),
        ('CHECK(cur==NM,', 'CHECK(v[EXK_BRIDGE]==0,"no bridges placed"); CHECK(cur==NM,'),
    ]
    for old, new in changes:
        if fixture.count(old) != 1:
            raise ValueError("EP6 simulation fixture changed")
        fixture = fixture.replace(old, new)
    # Only disable the impossible direct placement in the campaign. The
    # independent bridge cost and save/restore tests earlier still run.
    fixture, n = re.subn(r'(?m)^ *if\(\(cur==7\|\|cur==11\).*$', '', fixture)
    if n != 1:
        raise ValueError("EP6 bridge placement fixture changed")
    return fixture


def verify_gameplay(rom):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        start = 0x1AA3610
        (root / 'missions.bin').write_bytes(rom[start:start+404*16])
        env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0')
        for name, source in [('controls', CONTROLS), ('campaign', _campaign())]:
            (root / (name + '.c')).write_text(source)
            subprocess.run(['cc', '-I', str(TOOLS), '-O1', '-no-pie',
                            '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                            name + '.c', '-o', name], cwd=root, check=True)
            run = subprocess.run([str(root / name)], cwd=root, env=env, text=True,
                                 stdout=subprocess.PIPE, timeout=90)
            if run.returncode:
                raise ValueError('EP6 ' + name + ' failed ' + run.stdout[-1200:])
        results = re.findall(r'run (\d+): missions done on days ([\d ]+)\(pop (\d+), working (\d+), (\d+) buildings, (\d+) road cells, (\d+) loads\)', run.stdout)
        if len(results) != 3 or any(len(r[1].split()) != 16 for r in results):
            raise ValueError('EP6 incomplete campaign test')
        return dict(host_campaign_runs=3, chapters_per_run=16, tasks_per_run=48,
                    chapter_12_starting_loads=0, bridges_in_campaign=0,
                    finish_days=[int(row[1].split()[-1]) for row in results],
                    final_population=[int(row[2]) for row in results],
                    directional_steps=784, direct_bridge_controls=28)
