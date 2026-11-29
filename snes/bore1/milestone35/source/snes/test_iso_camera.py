from test_milestone6 import Machine as BaseMachine
from test_milestone4 import PX,PY,PACK,FAMILY,SCENE,ENX,ENY,REST
import struct,sys
# SELECT+X chooses camera without touching current campaign or family.
CAM=98;CHORD=0x2040
class Machine(BaseMachine):
    def walk(self,x,y):
        if "town_block" in self.labels:return super().walk(x,y)
        inverse=((0x100,0x200,0x400,0x800),(0x400,0x800,0x200,0x100),(0x200,0x100,0x800,0x400),(0x800,0x400,0x100,0x200))
        for _ in range(300):
            dx=x-self.mem[PX];dy=y-self.mem[PY]
            if not (dx or dy):self.frame(0);return
            self.frame(inverse[self.mem[CAM]][0 if dx>0 else 1 if dx<0 else 2 if dy>0 else 3])
        raise AssertionError(('camera walk failed',x,y,self.mem[PX],self.mem[PY]))
def actor(c,tile):
    for i in range(0,28,4):
        if c.oam[i+2] in tile and c.oam[i+1]<224:return tuple(c.oam[i:i+2])
    raise AssertionError(('missing actor',tile,c.oam[:8]))

def expected(v,x,y):
    return ((102+6*(x-y),18+3*(x+y)),(288-6*(x+y),102+3*(x-y)),(120-6*(x-y),195-3*(x+y)),(-66+6*(x+y),111-3*(x-y)))[v]
def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    maps=[];p,f=c.mem[PACK],c.mem[FAMILY]; c.mem[PX]=12;c.mem[PY]=15
    for v in range(4):
        c.mem[25]=1;c.stack.append(l['frame']);c.pc=l['sprite'];c.run_to_frame()
        assert actor(c,(96,98))==expected(v,12,15),(v,c.oam[:2])
        maps.append(tuple(c.vram[7*32:22*32]));c.taps(CHORD)
        assert c.mem[CAM]==(v+1)%4 and (c.mem[PACK],c.mem[FAMILY])==(p,f),'camera chord changes campaign or does not rotate'
    assert len(set(maps))==4
    for v in range(4):
        assert c.mem[CAM]==v
        for x in range(4,28):
            for y in range(9,20):
                c.mem[PX]=x;c.mem[PY]=y;c.stack.append(l['frame']);c.pc=l['sprite'];c.run_to_frame()
                assert actor(c,(96,98))==expected(v,x,y),(v,x,y,c.oam[:2],expected(v,x,y))
        c.taps(CHORD)
    c.use_at(15,19);assert c.mem[SCENE]==1
    c.taps(CHORD);assert c.mem[CAM]==1
    c.taps(0x2000,2);c.mem[REST]=8;c.use_at(23,19);assert c.mem[SCENE]==2
    assert actor(c,(100,))==expected(1,c.mem[ENX],c.mem[ENY]);c.taps(CHORD);assert c.mem[CAM]==2
    return dict(frames=c.frames,instructions=c.instructions,positions=1056,angles=4)
if __name__=='__main__':
    import build_milestone12 as b
    print(test(b))
