"""Pixel scenery for San Boreas. Convert original indexed drawings to ROM tables."""
from pathlib import Path
import random,re

def scenery(perspective=False):
    rng=random.Random(908)
    def art(w,h):
        grid=[bytearray(w) for _ in range(h)]
        def box(x,y,l,d,c):
            a,b=max(0,x),min(w,x+l)
            if a<b:
                for j in range(max(0,y),min(h,y+d)):grid[j][a:b]=bytes([c])*(b-a)
        def blob(x,y,r,c):
            for v in range(-r,r+1):
                b=int((r*r-v*v)**.5)
                box(x-b,y+v,2*b+1,1,c)
        return grid,box,blob
    sky,r,d=art(480,116)
    for y in range(116):r(0,y,480,1,18+min(y//5,15))
    for x,y in [(29,15),(141,5),(202,18),(338,11),(312,26),(426,21)]:
        for i in range(5):r(x+rng.randrange(30),y+i*2,rng.randrange(7,41),2,34)
    for x in [103,361]:
        d(x,26,17,35);d(x,26,14,36)
        for k in range(3):r(x-17,30+k*4,35,1,26+k)
    for k in range(2):
        for x in range(0,480,12+3*k):
            y=rng.randrange(27+11*k,61+7*k)
            r(x+5,y-7,1,9,37+k);r(x+2,y-2,7,4,37+k)
            r(x,y,15+3*k,80,37+k);r(x,y,2,80,39)
            for v in range(y+2,83,5):
                for u in range(x+4,x+13,4):
                    if rng.randrange(4)==0:r(u,v,2,2,40)
    r(0,78,480,38,41);r(0,78,480,1,40)
    for i in range(140):r(rng.randrange(480),rng.randrange(79,116),rng.randrange(2,13),1,rng.choice((39,40,42)))
    # The waterfront has its own colour ramp so we can light it independently.
    street,r,d=art(960,116)
    for y,n,c in [(87,1,17),(91,1,17),(98,18,17),(98,2,16),(100,1,1),(110,1,1),(111,3,16),(114,2,1)]:
        r(0,y,960,n,c)
    for x in range(0,960,24):r(x,86,2,12,1);r(x+2,111,1,3,17)
    for x in range(0,960,31):r(x,101,1,9,1);r(x-5,104,5,1,38)
    if perspective:
        # Receding paving seams and contact shading are baked in the same
        # 960x116 background: no additional runtime draw calls or VRAM.
        for x in range(12,960,48):
            for row in range(8):
                r(x+row//2,102+row,2,1,38)
        for x in range(0,960,48):
            for row in range(3):
                r(x-row,111+row,1,1,39)
    def tree(x,y):
        r(x-2,y-26,5,28,1);r(x,y-24,2,24,15)
        for u,v in [(0,-33),(-6,-25),(5,-24)]:
            for j,c in enumerate([1,11,13,12]):d(x+u-j,y+v-j,9-j*2,c)
        r(x-6,y-1,13,2,1)
    for x in [38,94,123,236,356,475,494,560,598,716,843,895]:tree(x,98)
    def window(x,y,w,h):
        r(x-2,y-2,w+4,h+5,1);r(x,y,w,h,2);r(x+2,y,w-2,h-3,11)
        for i in range(w-2):r(x+i,y+(w-2-i)//2,2,min(3,h//3),3)
        r(x+w//2,y,2,h,1);r(x-2,y+h,w+4,2,16)
    for j,x in enumerate(range(180,820,120)):
        if j==3:
            for i in range(2):
                r(x-30,85+i*6,25,4,15);r(x-30,85+i*6,25,1,7)
                r(x-29+i*21,94,2,5,1)
            r(x+14,72,3,27,15);r(x+6,63,20,15,1);r(x+7,64,18,13,11)
            for a,b,s in [(-4,-2,2),(0,-4,2),(4,-2,2),(0,3,3)]:d(x+16+a,70+b,s,4)
            continue
        color,trim=[(7,8),(12,11),(10,9),(11,13),(6,7),(16,2)][j]
        y=[55,57,46,0,62,52][j];w=[37,43,46,0,45,44][j]
        if perspective:
            # One stable oblique vanishing direction across all six stops.
            # Draw the darker side and roof thickness behind the front;
            # keep the authored door, sign, and window positions unchanged.
            for depth in range(3,11):
                top=y-3-depth//2
                bottom=99-depth//4
                r(x+w+depth,top,1,bottom-top,38 if depth==10 else 37)
                r(x+w+depth,top,1,3,39)
                r(x+w+depth,bottom-2,1,2,1)
            for v in range(max(y+11,70),88,12):
                r(x+w+5,v-1,4,5,1)
                r(x+w+6,v,2,3,40)
            r(x+w+3,98,9,2,1)
        r(x-w-2,y-3,w*2+5,102-y,1);r(x-w,y,w*2,97-y,color)
        for i in range(y+2,96,4):
            r(x-w,i,2*w,1,trim)
        if j==0:
            for i in range(24):
                for k,c in [(0,1),(3,15),(5,8)]:r(x-42+2*i,y-i-k,85-4*i,2,c)
            r(x-23,y-22,7,12,1);r(x-22,y-22,5,10,15)
            window(x-6,y-14,12,9)
        else:
            r(x-w-5,y-5,2*w+10,7,1);r(x-w-4,y-4,2*w+8,3,trim)
            if j==5:
                d(x,y-6,12,1);d(x,y-6,9,5);r(x,y-12,1,6,1);r(x,y-7,6,1,1)
        for pos in [x-w+4,x+13]:window(pos,70,w-17,17)
        r(x-10,68,21,30,1);r(x-8,70,17,27,15);r(x-6,72,13,12,40)
        r(x+5,87,2,2,6);r(x-13,97,27,2,16)
        if j==1:
            for i in range(-8,8):r(x+6*i,61,6,9+(i%2),8 if i%2 else 5)
        if j==2:
            r(x-w,49,2*w,15,1);r(x-w,49,2*w,1,9);r(x-w,63,2*w,1,9)
            for u in range(x-w+2,x+w,5):r(u,67,2,2,6)
        if j==4:
            for i in range(3):
                u=x-39+i*10;v=89-i%2*7
                r(u,v,11,10,1);r(u+1,v+1,9,8,7);r(u+4,v+1,2,4,5)
    for x in [110,248,369,462,592,704,828]:
        r(x,65,2,35,1);r(x-3,62,8,9,1);r(x-2,63,6,6,40);r(x,64,2,4,5);r(x-2,99,6,1,1)
    for y,row in enumerate(street):
        for x,c in enumerate(row):
            if c==0:row[x]=sky[y][x%480]
    return sky,street

def verify_perspective():
    # Same allocation, palette and entry positions as the previous artwork.
    old_sky,old_street=scenery()
    sky,street=scenery(True)
    assert sky==old_sky and len(street)==116 and all(len(row)==960 for row in street)
    assert max(max(row) for row in street)<=42
    assert all(street[83][x]==old_street[83][x] for x in (180,300,420,540,660,780))
    changed=sum(a!=b for old,row in zip(old_street,street) for a,b in zip(old,row))
    assert 500<changed<10000
    return dict(background_width=960,background_height=116,changed_pixels=changed,
                palette_entries=43,door_centers_preserved=True,extra_runtime_layers=0)

def write(path,perspective=False):
    sky,street=scenery(perspective)
    source=Path(__file__).with_name('night_shift.c').read_text()
    glyph=re.search(r'static const B glyph.*?};',source,re.S)[0]
    def table(name,rows):
        return 'static const unsigned char '+name+'[] __attribute__((aligned(4)))={\n'+''.join(','.join(map(str,row))+',\n' for row in rows)+'};\n'
    path.write_text(glyph+'\n'+table('horizon',sky)+table('shore',street))
