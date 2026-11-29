"""Remaining stock gameplay regressions and extended SA-1 integrated paths."""
import sys,json,hashlib
from pathlib import Path
import build_milestone25 as stock,build_milestone26_sa1 as sa
import verify_m23 as v
from test_m26_runtime import SA1Machine
import test_milestone6 as g,test_m23_interface as ui,test_m13_editor as editor,test_milestone5 as apu
from test_milestone4 import PX,PY,SCENE,CASH
from render_m14_preview import Machine
from gba_materials import PHASE_MATERIALS
from test_m24_capacity import verify_scene
import struct

def main():
  report={};v.b=stock
  for name,fn in [('stock_reach_and_clinic',v.reach_and_clinic),('stock_save_fallback',v.saves)]:
    report[name]=fn();print(name,'PASS',flush=True)
  rom,l=stock.build();c=Machine(rom,l,apu=False);c.run_to_frame()
  for q,phase in ((44,1),(59,2),(134,3),(149,0)):
    c.mem[88]=q;c.mem[11]=239;c.frame();assert struct.unpack('<256H',c.cgram)[80:128]==PHASE_MATERIALS[phase]
  report['stock_material_lighting']=dict(phases=4);print('stock_material_lighting PASS',flush=True)
  # Skip the artificial idle spin in the cooperative scheduler for these tests;
  # the full runtime harness separately exercised real busy/timeout interleavings.
  class FastMachine(SA1Machine):
    def step(self):
      w=self.worker
      if w and w.pc==sa.worker()[1]['idle'] and self.iram[0x401]==0:
        self.halt=True
        try:super().step()
        finally:self.halt=False
      else:super().step()
  # Worker assembler is deterministic; avoid rebuilding its label table on each instruction.
  idle=sa.worker()[1]['idle'];sa.worker=lambda old=sa.worker():old
  for name,module in [('sa1_gameplay_and_hud',g),('sa1_pause_settings',ui),('sa1_furniture_editor',editor)]:
    old=module.Machine;module.Machine=FastMachine
    try:report[name]=module.test(sa);print(name,'PASS',flush=True)
    finally:module.Machine=old
  Path('m26_extra_verification.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
