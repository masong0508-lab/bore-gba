"""Fresh M35 regression against both emitted cartridge configurations."""
import sys,json,traceback,hashlib,types
from pathlib import Path
import verify_m31 as base,verify_m28 as v,build_milestone35 as m
import build_milestone25 as old,build_milestone26_sa1 as sa
from test_m30 import test as flow
from test_m31 import test as community
from test_m31_hud import test as hud
from test_m32 import test as residences
from test_m33 import test as land
from test_m34_audio import audio
m.world=m.m.m31.world;m.RADDRS=m.m.m31.RADDRS;m.RLENS=m.m.m31.RLENS;m.RDEST=m.m.m31.RDEST
v.m=m;v.stock=types.SimpleNamespace(**{**vars(old),'build':m.Stock.build});v.enhanced=types.SimpleNamespace(**{**vars(sa),'build':m.Enhanced.build})
CASES={'flow':flow,'community':community,'hud':hud,'residences':residences,'land':land,'geometry':base.geometry,'audio':audio}

def main():
 out={};fail={}
 for mode in sys.argv[1:] or ('flow','community','hud','residences','land','geometry','sa1','legacy','audio'):
  if mode=='legacy':jobs=[('legacy',v.old_suites)]
  elif mode=='sa1':jobs=[('worker',v.sa1)]
  else:jobs=[(mode+'_'+n,lambda c=c,b=b:CASES[mode](c,b)) for n,c,b in [('stock',v.Machine,m.Stock),('sa1',v.FastSA1,m.Enhanced)]]
  for n,f in jobs:
   try:out[n]=f();print(n,'PASS',str(out[n])[:320],flush=True)
   except Exception as e:traceback.print_exc();fail[n]=repr(e);print(n,'FAIL',flush=True)
   Path('m35_regression_'+(sys.argv[1] if len(sys.argv)>1 else 'all')+'.json').write_text(json.dumps(dict(passed=out,failed=fail),indent=2,default=str))
 return bool(fail)
if __name__=='__main__':sys.exit(main())
