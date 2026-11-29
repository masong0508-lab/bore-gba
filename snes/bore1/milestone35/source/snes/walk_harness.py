"""Independent grid navigation for smoke tests now that some scenery is solid."""
from collections import deque
from test_milestone4 import PX,PY,SCENE
INVERSE=((0x100,0x200,0x400,0x800),(0x400,0x800,0x200,0x100),(0x200,0x100,0x800,0x400),(0x800,0x400,0x100,0x200))
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
TOWN_SOLID={(x,y) for a,b,c,d in ((5,6,8,9),(13,14,8,9),(22,23,8,9),(21,22,17,18)) for x in range(a,b+1) for y in range(c,d+1)}
def next_direction(start,goal,blocked):
    queue=deque([(start,None)]);seen={start}
    while queue:
        (x,y),first=queue.popleft()
        if (x,y)==goal:return first
        for i,(dx,dy) in enumerate(DIRECTIONS):
            q=x+dx,y+dy
            if q in seen or q in blocked or not (4<=q[0]<=27 and 9<=q[1]<=19):continue
            seen.add(q);queue.append((q,i if first is None else first))
    raise AssertionError(('unreachable',start,goal,blocked))
def walk(c,x,y,cam=0):
    for _ in range(600):
        start=c.mem[PX],c.mem[PY];goal=x,y
        if start==goal:c.frame(0);return
        blocked=TOWN_SOLID if c.mem[SCENE]==1 else {(c.mem[112],c.mem[113]),(c.mem[114],c.mem[115])} if c.mem[SCENE]==0 else set()
        if c.mem[SCENE]==0 and "home_fixed_block" in c.labels:blocked=blocked|{(6,9),(23,9),(6,18),(22,18)}
        i=next_direction(start,goal,blocked);c.frame(INVERSE[cam][i])
    raise AssertionError(('walk failed',goal,start))
