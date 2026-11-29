"""Run inherited M25/M26 regressions against the exact M27 builds."""
import sys,types,json,hashlib,struct
from pathlib import Path
import build_milestone27 as m
import build_milestone25 as oldstock
import build_milestone26_sa1 as oldsa
import verify_m25_stock as v
import test_m26_runtime as sa
import verify_m26_extra as extra

def wrap(old,new):
    return types.SimpleNamespace(**{**vars(old),'build':new.build})
stock=wrap(oldstock,m.Stock);enhanced=wrap(oldsa,m.Enhanced)
if sys.argv[1]=='stock':
    v.b=stock;sys.argv=[sys.argv[0],'bore1-m27-stock.sfc'];v.main();Path('m25_stock_verification.json').rename('m27_stock_verification.json')
elif sys.argv[1]=='sa1':
    sa.stock=stock;sa.sa=enhanced
    rom,l=m.Enhanced.build();assert bytes(rom)==Path('bore1-m27-sa1.sfc').read_bytes()
    report=sa.verify(rom,l);Path('m27_sa1_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
elif sys.argv[1]=='extra':
    extra.stock=stock;extra.sa=enhanced;extra.main();Path('m26_extra_verification.json').rename('m27_extra_verification.json')
