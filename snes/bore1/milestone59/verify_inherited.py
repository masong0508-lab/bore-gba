#!/usr/bin/env python3
"""Run inherited non-audio gameplay gates on the actual packaged M59 safe ROMs."""
import argparse,json,sys,types,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone40'))
import build_milestone59 as current
import verify_m40 as inherited
import test_milestone40 as growth

def main():
    p=argparse.ArgumentParser()
    p.add_argument('group',choices=('growth',*(g for g in inherited.GROUPS if g!='audio')))
    p.add_argument('--rom-dir',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args()
    def target(name):
        path=a.rom_dir.resolve()/f'bore1-m59-{name}'
        def build():
            return bytearray(path.with_suffix('.sfc').read_bytes()),json.loads(path.with_suffix('.labels.json').read_text())
        return types.SimpleNamespace(build=build)
    stock,enhanced=target('stock'),target('sa1')
    a.out_dir.mkdir(parents=True,exist_ok=True)
    if a.group=='growth':
        growth.TARGETS=tuple((name,model,stock if name=='stock' else enhanced,old) for name,model,_,old in growth.TARGETS)
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(growth))
        if not result.wasSuccessful():raise SystemExit(1)
        report={'milestone':59,'tests':result.testsRun,'passed':True}
    else:
        inherited.current=types.SimpleNamespace(m35=current.m35,Stock=stock,Enhanced=enhanced)
        inherited.run_group(a.group,a.out_dir)
        path=a.out_dir/f'm40_{a.group}.json';report=json.loads(path.read_text());path.unlink()
        report['milestone']=59
    (a.out_dir/f'm59_{a.group}.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
