#!/usr/bin/env python3
"""Compare the reconstructed RGB555 source sprites with the actual GBA ROMs.
The GBA item baker stores the opaque span of every row consecutively, including
transparent pixels INSIDE a span. Searching for the complete span payload is
independent of the location of the generated itemPix table in each build.
No claims of pixel equality are made after SNES scaling/quantization.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from gba_furniture_art import SLOTS,KEY,source_sprite,art_stats

def payload(kind,view):
    result=[]
    for row in source_sprite(kind,view):
        xs=[i for i,c in enumerate(row) if c!=KEY]
        if xs:result.extend(row[xs[0]:xs[-1]+1])
    return struct.pack('<%dH'%len(result),*result)

def test(paths):
    evidence=[]
    for p in paths:
        data=p.read_bytes();rows=[]
        for k in SLOTS:
            # Original GBA V_TABLE has only a single baked sprite. All 16
            # rotating fixtures and the table's original view are present.
            for r in range(1 if k=='TABLE' else 4):
                sprite=payload(k,r);offset=data.find(sprite)
                assert offset>=0,(p,k,r)
                rows.append(dict(kind=k,rotation=r,bytes=len(sprite),offset=hex(offset),sha256=hashlib.sha256(sprite).hexdigest()))
        assert len(rows)==17
        evidence.append(dict(rom=str(p),sha256=hashlib.sha256(data).hexdigest(),source_payloads=rows))
    s=art_stats();assert s['new_palette_weighted_error']<s['old_palette_weighted_error']*0.03 and s['exact_rgb555_pixels']*100>=s['opaque_pixels']*85
    return dict(original_payloads_per_rom=17,additional_table_views=3,art_stats=s,reference_roms=evidence,note='Palette error compares the exact same scaled source pixels mapped to M19 scenery colors versus M20 dedicated RGB555 colors. Not a whole-screen similarity score.')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('rom',nargs='+',type=Path);ap.add_argument('--output',type=Path,default=Path('m20_furniture_reference.json'));a=ap.parse_args();report=test(a.rom);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='reference_roms'},indent=2))
