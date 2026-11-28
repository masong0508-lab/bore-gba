#!/usr/bin/env python3
"""Read the actual GBA Toukebox event tables and PCM banks, without rewriting music.
Run the normal Winner/DUCK & COVER asset installers first for their latest mix.
Names, order, and debug/story visibility are read from the game headers.
"""
import re, struct
from pathlib import Path

def parse_catalog(root):
    root=Path(root)
    songs=re.findall(r'^\s*SONG_(XM|ADP)\(\s*(\w+)\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\)',(root/'source/songs.h').read_text(),re.M)
    artists=dict(re.findall(r'^\s*ARTIST\("([^"]+)","([^"]+)"\)',(root/'source/artists.h').read_text(),re.M))
    locked=set(re.findall(r'^\s*UNLOCK\("([^"]+)"', (root/'source/unlocks.h').read_text(),re.M))
    return [dict(kind=k,id=s,title=t,path=p,artist=artists.get(t,''),hidden=t.endswith(' (ORIGINAL)') or t.startswith('PLACEHOLDER'),locked=t in locked) for k,s,t,p in songs]

class Bank:
    def __init__(self,root):
        self.root=Path(root)
        self.catalog={s['id']:s for s in parse_catalog(root)}
        self.header=(self.root/'source/musicdata.h').read_text()
        self.bin=(self.root/'source/music/xmdata.bin').read_bytes()
        self.extra=b''
        h=self.root/'source/duckcover_remix.h'
        if h.exists():
            self.header+='\n'+h.read_text()
            self.extra=(self.root/'source/music/duckcover_vocals.bin').read_bytes()
        self.symbols={m[0]:(int(m[1]),int(m[2])) for m in re.findall(r'\.global (\w+)\\n\w+:\\n\.incbin \\"source/music/xmdata\.bin\\",(\d+),(\d+)',self.header)}
    def arr(self,name):
        m=re.search(r'\b'+re.escape(name)+r'\[\d*\]\s*=\s*\{([^}]*)\}',self.header)
        if not m:raise ValueError('missing array '+name)
        return [x.strip() for x in m[1].split(',') if x.strip()]
    def ints(self,name):return [int(x,0) for x in self.arr(name)]
    def bytes(self,name,n=None):
        if name.startswith('dc_vocal_pcm+'):
            p=int(name.split('+')[1]);assert n is not None and p+n<=len(self.extra)
            return self.extra[p:p+n]
        if name in self.symbols:
            p,k=self.symbols[name];assert p+k<=len(self.bin) and (n is None or n<=k)
            return self.bin[p:p+(k if n is None else n)]
        return bytes(self.ints(name))
    def get(self,sid):
        meta=self.catalog[sid];assert meta['kind']=='XM'
        m=re.search(r'\bXmSong\s+xm_'+re.escape(sid)+r'\s*=\s*\{([^}]*)\}',self.header)
        if not m:raise ValueError('missing compiled song '+sid)
        a=[x.strip() for x in m[1].split(',')];assert len(a)==15,(sid,a)
        order,rows,off,ev,vt,anc,fx,lens,data,bl,br=a[:11]
        norder,loop,rowN,rfr=map(int,a[11:])
        order,rows,off,vt,anc,fx,lens,bl,br=map(self.ints,(order,rows,off,vt,anc,fx,lens,bl,br))
        data=self.arr(data);ev=self.bytes(ev)
        assert len(order)==norder and len(anc)==len(lens)==len(data)<=32 and len(bl)==len(br)==7 and 0<=loop<norder
        samples=[self.bytes(p,n) if n and p!='0' else b'' for p,n in zip(data,lens)]
        patterns=[]
        for pi,n in enumerate(rows):
            p=off[pi];grid=[]
            while len(grid)<n:
                h=ev[p];p+=1
                if h&128:
                    assert h&127;grid.extend([] for _ in range(h&127));continue
                assert h<=16
                row=[]
                for _ in range(h):
                    w=int.from_bytes(ev[p:p+3],'little');p+=3
                    v=vt[(w&255)|((w>>22)<<8)]
                    row.append((v&15,(v>>4)&31,(v>>9)&7,(w>>8)&127,(w>>15)&127))
                grid.append(row)
            assert len(grid)==n
            patterns.append(grid)
        grid=[r for i in order for r in patterns[i]]
        assert all(0<=ch<16 and 0<=ins<len(samples) and 0<=bus<7 and (nt==96 or nt<96 and samples[ins]) for row in grid for ch,ins,bus,nt,v in row)
        return dict(meta=meta,order=order,rows=rows,off=off,ev=ev,vt=vt,anc=anc,fx=fx,lens=lens,samples=samples,bl=bl,br=br,loop=loop,rowN=rowN,rfr=rfr,grid=grid)
if __name__=='__main__':
    import sys,json
    bank=Bank(sys.argv[1])
    print(json.dumps(list(bank.catalog.values()),indent=2))
