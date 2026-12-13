"""Exercise the installed practice hooks at the original match controller call sites."""
import struct


def verify(rom):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R4, UC_ARM_REG_R5,
                                   UC_ARM_REG_R9, UC_ARM_REG_SP, UC_ARM_REG_PC,
                                   UC_ARM_REG_LR)

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for address, size in ((0x08000000, 0x2000000), (0x02000000, 0x40000), (0x03000000, 0x8000)):
        cpu.mem_map(address, size)
    cpu.mem_write(0x08000000, bytes(rom))
    marker = 0x02001840
    sp = 0x03007800
    armor = bytes(range(16))

    def run(start, end):
        cpu.reg_write(UC_ARM_REG_SP, sp)
        cpu.emu_start(start + 1, end, count=500)
        assert cpu.reg_read(UC_ARM_REG_PC) == end and cpu.reg_read(UC_ARM_REG_SP) == sp
        assert bytes(cpu.mem_read(marker-16, 16)) == armor
        assert bytes(cpu.mem_read(marker+1, 16)) == armor

    # Capture what the native HUD sees on its first paint, immediately after
    # both native fighter resets. No save or mission hardware is mapped.
    def display(uc, addr, size, ctx):
        hud_calls.append((addr, uc.reg_read(UC_ARM_REG_R0)))
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    for hud in (0x098e0b08, 0x098e70bc):
        cpu.hook_add(UC_HOOK_CODE, display, begin=hud, end=hud)
    cpu.mem_write(marker-16, armor)
    cpu.mem_write(marker+1, armor)
    checks = 0
    for ballz in (False, True):
        if ballz:
            choose, slot, multiple = 0x098e751c, 84, 128
            start, hud, actor, stride, health = 0x098e76a4, 0x098e70bc, 0x0203c340, 144, 40
            leave, cleanup, wins, actor_reg = 0x098e7a2e, 0x098e7e20, 68, UC_ARM_REG_R5
            next_round, victory, defeat = 0x098e7a40, 0x098e7fe4, 0x098e80c4
        else:
            choose, slot, multiple = 0x098e238a, 100, 172
            start, hud, actor, stride, health = 0x098e28b2, 0x098e0b08, 0x02001e4c, 168, 20
            leave, cleanup, wins, actor_reg = 0x098e303e, 0x098e3212, 48, UC_ARM_REG_R9
            next_round, victory, defeat = 0x098e3054, 0x098e355c, 0x098e36c0
        for practice, stage, hp in [(0,0,100), (1,0,100), (9,8,100), (17,0,25), (25,8,25),
                                    *((65+i,i,100) for i in range(9)), *((81+i,i,25) for i in range(9))]:
            cpu.mem_write(marker, bytes([practice]))
            cpu.mem_write(sp, bytes(220))
            run(choose, choose+4)
            assert struct.unpack('<I', cpu.mem_read(sp+slot,4))[0] == stage, 'wrong starting rival'
            assert struct.unpack('<I', cpu.mem_read(sp+multiple,4))[0] == stage*4, 'wrong rival table offset'

            fighters = bytearray(b'\xa5' * (2*stride))
            for offset in (health, stride+health):
                struct.pack_into('<2i', fighters, offset, 100, 100)
            cpu.mem_write(actor, bytes(fighters))
            cpu.reg_write(UC_ARM_REG_R0, 30)
            cpu.reg_write(UC_ARM_REG_R4, 987654)
            hud_calls = []
            run(start, start+4)
            assert hud_calls == [(hud, 30)] and cpu.reg_read(UC_ARM_REG_R4) == 987654
            struct.pack_into('<2i', fighters, health, hp, hp)
            assert bytes(cpu.mem_read(actor, len(fighters))) == fighters, 'incorrect initial health or damage trail'

            for p, o, ladder_target in [(1,0,next_round), (0,1,next_round), (2,0,victory), (0,2,defeat)]:
                cpu.mem_write(marker, bytes([practice]))
                cpu.mem_write(actor+wins, struct.pack('<I', p))
                cpu.mem_write(actor+stride+wins, struct.pack('<I', o))
                cpu.reg_write(actor_reg, actor)
                run(leave, cleanup if practice else ladder_target)
                assert cpu.mem_read(marker,1)[0] == (32+p if practice>=16 else practice)
                checks += 1
    return checks


def verify_labels(rom):
    """Read the actual Face/Mark and Gear/Pin captions from a rendered editor."""
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR
    from . import ep4, fitting

    title="EP5 Doin' BorverTime"
    columns={'E':[127,73,73,73,65], 'P':[127,9,9,9,6], '5':[39,69,69,69,49],
             'D':[127,65,65,34,28], 'o':[56,68,68,56], 'i':[125], 'n':[124,8,4,120],
             "'":[4,3], 'B':[127,73,73,73,54], 'r':[124,8,4], 'v':[28,32,64,32,28],
             'e':[56,84,84,24], 'T':[1,1,127,1,1], 'm':[124,4,120,4,120]}
    expected=set()
    x=0
    for ch in title:
        if ch==' ':
            x+=3
            continue
        for dx,col in enumerate(columns[ch]):
            expected.update((x+dx,y) for y in range(7) if col&(1<<y))
        x+=len(columns[ch])+1
    left=165-x//2
    assert 95<=left and left+x<=236
    expected={(left+dx,118+y) for dx,y in expected}
    cpu=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for addr,size in [(ep4.GBA,0x2000000),(0x02000000,0x40000),(0x03000000,0x8000),(0x06000000,0x18000)]:
        cpu.mem_map(addr,size)
    cpu.mem_write(ep4.GBA,bytes(rom))

    def hook(cpu,addr,size,ctx):
        if addr==0x080279c4:
            k=next(inputs)
            if k==2:
                pixels=struct.unpack('<3120H',cpu.mem_read(0x06000000+114*480,3120*2))
                actual={(i%240,114+i//240) for i,c in enumerate(pixels) if c==31+24*32+9*1024}
                assert actual==expected
            cpu.reg_write(UC_ARM_REG_R0,k)
        cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
    for addr in [0x098e1e80,0x099d2b18,0x08027e08,0x0802f1f8,0x080279c4]:
        cpu.hook_add(UC_HOOK_CODE,hook,begin=addr,end=addr)
    for tab in [256,512]:  # R reaches FACE from STYLE; L wraps to GEAR.
        inputs=iter([0,tab,0,128,0,128,0,128,0,16,0,2,0])
        stop=0x08010000
        cpu.reg_write(UC_ARM_REG_SP,0x03007800)
        cpu.reg_write(UC_ARM_REG_LR,stop+1)
        cpu.emu_start(ep4.GBA+fitting.START+1,stop,count=2500000)
        assert cpu.reg_read(UC_ARM_REG_PC)==stop and next(inputs,None) is None
    return 2


def verify_circuit(rom, *, survival=False, crossover=False):
    """Enter the actual Fight Modes controller and follow full Circuit, Survival or Cup runs."""
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                                   UC_ARM_REG_R4, UC_ARM_REG_LR, UC_ARM_REG_SP, UC_ARM_REG_PC)

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for address, size in ((0x08000000, 0x2000000), (0x02000000, 0x40000), (0x03000000, 0x8000)):
        cpu.mem_map(address, size)
    cpu.mem_write(0x08000000, bytes(rom))
    menu, arcade, ballz = 0x098e8468, 0x098e226c, 0x098e7420
    backdrop, banner, text = 0x08038fec, 0x08050280, 0x0300072c
    marker = 0x02001840

    def label(addr):
        return bytes(cpu.mem_read(addr, 64)).split(b'\0')[0].decode()

    advice = {
        'AKIRA YAWNKI':'Slow approach. Jab as he steps in.',
        'PAI CHAN-MEH':'Quick feet. Guard, then punch.',
        'LAU SNOOZE':'Heavy hits. Block before you answer.',
        'WOLF HAWKYAWN':'Keep room to step back after a kick.',
        'JEFFRY MCSNORE':'Slow and strong. Let him miss first.',
        'KAGE-MARU-ZZZ':'Fastest rival. Guard his approach.',
        'SARAH BORYANT':'Fast pressure. Hold the ring center.',
        'JACKY BORYANT':'Strong counters. Use short attacks.',
        'BORAL':'Frequent guard. Throw close with A+B.',
    }

    # Use EP4's own text widths, on the same 240x160 grid as the GBA.
    from .ep4 import _widths
    widths = _widths()

    line_bounds = {}
    def observe(uc, addr, size, ctx):
        if addr in (backdrop,banner,text):
            if addr==backdrop:
                paint.clear()
                line_bounds.clear()
                paint.append('background')
            elif addr==text:
                line = label(uc.reg_read(UC_ARM_REG_R2))
                if survival or crossover:
                    x, y = uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1)
                    assert x + sum(widths[c] for c in line) <= 237 and y <= 151, (x,y,line)
                    if crossover:
                        end = x + sum(widths[c] for c in line)
                        for (a,b),right in line_bounds.items():
                            assert y+7<=b or y>=b+7 or end<=a or x>=right, (x,y,line,line_bounds)
                        line_bounds[x,y] = end
                paint.append(line)
            uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
            return
        event, *args = script.pop(0)
        if addr == menu:
            assert event == 'menu', (event,hex(addr))
            heading, selected, *score = args
            title = label(uc.reg_read(UC_ARM_REG_R0))
            assert title == heading, (title, heading)
            n = uc.reg_read(UC_ARM_REG_R2)
            entries = struct.unpack(f'<{n}I', uc.mem_read(uc.reg_read(UC_ARM_REG_R1), 4*n))
            options = [label(p) for p in entries]
            assert selected is None or selected in options, (selected, options)
            if heading!='BORTUA FIGHTER':
                assert 'background' in paint,(heading,paint)
                if crossover:
                    assert max(sum(widths[c] for c in line) for line in [title]+options) <= 196
                    for line in score:
                        if isinstance(line,list):
                            assert [value for value in paint if value[:3] in ('2D ','3D ')]==line,paint
                        else:
                            assert line in paint,(heading,line,paint)
                    if heading[1:3]=='/6':
                        assert advice[heading.split('   ')[1]] in paint
                        assert ('R guards.' if 'BALLZ 3D' in paint else 'L or R guards.') in paint
                        if 'SCOUT CARD' in options:
                            assert ('TRIPLE   25 HP / 3 PTS' in options)==('TRIPLE READY' in paint), (options,paint)
                            assert options[0]=='FIGHT   100 HP / 1 PT'
                elif survival:
                    if score:
                        kits, points, best, mode = score
                        assert f'KITS {kits}' in paint and f'SCORE {points:02}' in paint and f'BEST {best:02}' in paint, paint
                        if heading[1:3]=='/9':
                            assert ('KIT  100 HP   /   1 PT' in options)==bool(kits),options
                            assert options[0]=='FIGHT  25 HP   /   2 PTS' and options[-1]=='LEAVE RUN'
                            assert ('R guards.' if mode else 'L or R guards.') in paint
                            assert advice[heading.split('   ')[1]] in paint
                            assert 'A+B throws up close.' in paint
                            assert ('FINAL RIVAL' if heading.startswith('9/') else 'UP NEXT') in paint
                        elif heading.startswith('RUN OVER'):
                            assert 'Defeated by' in paint
                        else:
                            assert ('PERFECT SCORE   18/18' if points==18 else 'ALL NINE RIVALS BEATEN') in paint
                        # Count illuminated cells, one per point, across the nine progress slots.
                        rows = [struct.unpack('<240H',uc.mem_read(0x02027270+480*y,480)) for y in (116,120)]
                        assert sum(row[15+24*i] in (0x233f,0x63ca) for row in rows for i in range(9))==points
                elif score:
                    assert 'BOUT RESULTS' in paint and score[0] in paint,(heading,score,paint)
                if heading=='RIVAL SCOUT':
                    assert 'A+B up close throws.' in paint and any('guards' in t for t in paint)
                if heading.startswith('BOUT '):
                    assert ('25 VS 100 HP' in paint)==(' / 25 HP' in options[0])
                    assert 'RIVAL SCOUT' in paint and advice[options[0].split(' /')[0]] in paint,(options[0],paint)
                paint.clear()
            value = -1 if selected is None else options.index(selected)
            assert uc.mem_read(marker, 1)[0] == 0, 'practice marker leaked into a menu'
        else:
            mode, rival, result, *comeback = args
            assert event == 'round' and addr == (arcade,ballz)[mode]
            assert uc.mem_read(marker, 1)[0] == 64+(16 if comeback else 0)+rival+1
            if result is not None:
                # The native match tail produces this outcome; verify() also runs the real tail.
                uc.mem_write(marker, bytes([32+result]))
            value = 0
        uc.reg_write(UC_ARM_REG_R0, value & 0xffffffff)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    paint = []
    for addr in (menu, arcade, ballz, backdrop, banner, text):
        cpu.hook_add(UC_HOOK_CODE, observe, begin=addr, end=addr)

    mode_names = ('ARCADE MODE   2D','BALLZ MODE   3D')
    cards = (
        ('LOCAL OPEN / 3', ((0,'AKIRA YAWNKI'),(1,'PAI CHAN-MEH'),(2,'LAU SNOOZE'))),
        ('CLUB CUP / 3', ((4,'JEFFRY MCSNORE'),(3,'WOLF HAWKYAWN'),(5,'KAGE-MARU-ZZZ'))),
        ('MASTERS / 3', ((6,'SARAH BORYANT'),(7,'JACKY BORYANT'),(8,'BORAL'))),
        ('COMEBACK CUP / 5', ((0,'AKIRA YAWNKI'),(3,'WOLF HAWKYAWN'),(5,'KAGE-MARU-ZZZ'),
                              (6,'SARAH BORYANT'),(8,'BORAL / 25 HP'))),
        ('GRAND CIRCUIT / 9', ((1,'PAI CHAN-MEH'),(4,'JEFFRY MCSNORE'),(0,'AKIRA YAWNKI'),
                               (5,'KAGE-MARU-ZZZ'),(2,'LAU SNOOZE'),(7,'JACKY BORYANT'),
                               (3,'WOLF HAWKYAWN'),(6,'SARAH BORYANT'),(8,'BORAL'))),
    )
    def final(wins,n):
        name = 'SWEEP' if wins==n else 'WON' if wins*2>n else 'LOST'
        return f'CIRCUIT {name} {wins}/{n}'
    def pick(heading, selected, *score):
        return ('menu',heading,selected,*score)

    def start(mode, card):
        return [pick('BORTUA FIGHTER','RIVAL CIRCUIT'),pick('RIVAL CIRCUIT',mode_names[mode]),
                pick('WIN A MAJORITY OF BOUTS',cards[card][0])]

    def sheet(wins,n):
        return ' '.join(['W' if w else 'L' for w in wins]+['-']*(n-len(wins)))

    def bouts(mode, card, wins):
        events = []
        n=len(cards[card][1])
        for i,(rival, name) in enumerate(cards[card][1]):
            events.extend((pick(f'BOUT {i+1}/{n}   WINS {sum(wins[:i])}/{n}',name,sheet(wins[:i],n)),
                           ('round',mode,rival,wins[i],*([True] if card==3 and i==4 else []))))
        return events

    def run(events):
        nonlocal script
        script = list(events)
        stop, sp = 0x08010000, 0x03007800
        cpu.reg_write(UC_ARM_REG_SP,sp)
        cpu.reg_write(UC_ARM_REG_LR,stop+1)
        cpu.reg_write(UC_ARM_REG_R4,0x22446688)
        cpu.emu_start(0x098e8341,stop,count=500000 if survival or crossover else 90000)
        assert not script and cpu.reg_read(UC_ARM_REG_PC)==stop
        assert cpu.reg_read(UC_ARM_REG_SP)==sp and cpu.reg_read(UC_ARM_REG_R4)==0x22446688
        assert cpu.mem_read(marker,1)[0]==0

    script = []
    back = pick('BORTUA FIGHTER',None)
    if crossover:
        return _crossover_routes(run, pick, back, mode_names)
    if survival:
        return _survival_routes(run, pick, back, mode_names)
    count = 0
    for mode in range(2):
        for card,(_,lineup) in enumerate(cards):
            n=len(lineup)
            for total in range(n+1):
                wins = [0]*(n-total)+[1]*total
                run(start(mode,card)+bouts(mode,card,wins)+[
                    pick(final(total,n),'FIGHT MODES',sheet(wins,n)),back])
                count+=1
        # Re-open scouting, cancel the finale from the VS screen, keep the run,
        # and finish it. Cancelling cannot add a loss or reset the prior scores.
        wins=[0,1,0,1,1]
        finale=pick('BOUT 5/5   WINS 2/5','BORAL / 25 HP','L W L W -')
        run(start(mode,3)+bouts(mode,3,wins)[:8]+[
            pick('BOUT 5/5   WINS 2/5','SCOUTING REPORT','L W L W -'),
            pick('RIVAL SCOUT',None),finale,('round',mode,8,None,True),
            pick('LEAVE THIS RUN?',None),finale,('round',mode,8,1,True),
            pick(final(3,5),None,sheet(wins,5)),back])
        count+=1
        empty=sheet([],9)
        run(start(mode,4)+[
            pick('BOUT 1/9   WINS 0/9','LEAVE CIRCUIT',empty),pick('LEAVE THIS RUN?','KEEP FIGHTING'),
            pick('BOUT 1/9   WINS 0/9','SCOUTING REPORT',empty),pick('RIVAL SCOUT','BACK TO MATCHUP'),
            pick('BOUT 1/9   WINS 0/9','PAI CHAN-MEH',empty),('round',mode,1,None),
            pick('LEAVE THIS RUN?','LEAVE CIRCUIT'),pick('WIN A MAJORITY OF BOUTS',None),
            pick('RIVAL CIRCUIT',None),back])
        count+=1
    # A VS-card / pause cancellation has no native result. Stay on the same
    # bout with its score intact, then accept a real withdrawal on the next.
    run(start(0,0)+bouts(0,0,[1,0,0])[:2]+[
        pick('BOUT 2/3   WINS 1/3','PAI CHAN-MEH'), ('round',0,1,None),
        pick('LEAVE THIS RUN?',None),pick('BOUT 2/3   WINS 1/3','PAI CHAN-MEH'),('round',0,1,1),
        pick('BOUT 3/3   WINS 2/3',None),pick('LEAVE THIS RUN?','LEAVE CIRCUIT'),
        pick('WIN A MAJORITY OF BOUTS',None),pick('RIVAL CIRCUIT',None),back])
    wins = (1,0,1)
    run(start(1,2)+bouts(1,2,wins)+[pick(final(2,3),'RUN IT BACK')]+bouts(1,2,(0,0,0))+[
        pick(final(0,3),'CHANGE CIRCUIT'),pick('WIN A MAJORITY OF BOUTS','LOCAL OPEN / 3')]+
        bouts(1,0,(1,1,1))+[pick(final(3,3),None),back])
    return count+2


def _survival_routes(run, pick, back, modes):
    """One loss ends a run. Both scoring options must use native one-round play."""
    from .ep4 import RIVALS
    start = pick('BORTUA FIGHTER','SURVIVAL')
    def select(mode):
        return pick('ONE LOSS ENDS THE RUN', modes[mode] if mode is not None else None)

    def bout(mode, wins, kits, choice, best=0):
        points = 2*wins - (3-kits)
        name = RIVALS[wins][0]
        return pick(f'{wins+1}/9   {name}',choice,kits,points,max(points,best),mode)

    risk = 'FIGHT  25 HP   /   2 PTS'
    kit = 'KIT  100 HP   /   1 PT'
    count = 0
    for mode in range(2):
        # Win all nine with no kits, spending three early, or saving one for BORAL.
        for used in ((),(0,1,2),(3,6,8)):
            events = [start,select(mode)]
            kits = 3
            for rival in range(9):
                boosted = rival in used
                events.extend((bout(mode,rival,kits,kit if boosted else risk),
                               ('round',mode,rival,1,*(() if boosted else (True,)))))
                kits -= boosted
            points = 18-len(used)
            verdict = 'NO KIT SWEEP   9/9' if not used else 'SURVIVED   9/9'
            run(events+[pick(verdict,'FIGHT MODES',kits,points,points,mode),back])
            count+=1
        # Cancel a kit from VS, keep the prior win, lose, rematch, switch to
        # the other ruleset, then come back. No score crosses between modes.
        run([start,select(mode),bout(mode,0,3,risk),('round',mode,0,1,True),
             bout(mode,1,3,kit),('round',mode,1,None),pick('LEAVE THIS RUN?',None),
             bout(mode,1,3,kit),('round',mode,1,0),
             pick('RUN OVER   1/9','REMATCH',2,2,2,mode),
             bout(mode,0,3,risk,2),('round',mode,0,0,True),
             pick('RUN OVER   0/9','CHANGE MODE',3,0,2,mode),
             select(1-mode),bout(1-mode,0,3,None),pick('LEAVE THIS RUN?','LEAVE RUN'),
             select(None),start,select(mode),bout(mode,0,3,'LEAVE RUN',2),
             pick('LEAVE THIS RUN?','KEEP FIGHTING'),bout(mode,0,3,kit,2),('round',mode,0,0),
             pick('RUN OVER   0/9',None,2,0,2,mode),back])
        count+=1
    return count


def _crossover_routes(run, pick, back, modes):
    """Alternate native controllers and account for each mode's one triple attempt."""
    start = pick('BORTUA FIGHTER','CROSSOVER CUP')
    normal, triple = 'FIGHT   100 HP / 1 PT', 'TRIPLE   25 HP / 3 PTS'
    rivals = ((0,'AKIRA YAWNKI'),(4,'JEFFRY MCSNORE'),(2,'LAU SNOOZE'),
              (5,'KAGE-MARU-ZZZ'),(6,'SARAH BORYANT'),(8,'BORAL'))
    styles = ('ARCADE 2D', 'BALLZ 3D')
    def opener(mode, best=0):
        return pick('CHOOSE OPENER',modes[mode] if mode is not None else None,
                    'GOAL 7 PTS','WIN A TRIPLE',f'BEST {best:02}')
    def bout(index, mode, points, ready, choice, *rows):
        return pick(f'{index+1}/6   {rivals[index][1]}',choice,styles[mode],f'PTS {points:02}',
                    'TRIPLE READY' if ready else 'TRIPLE USED','GOAL 7',*rows)

    def play(first, tries, wins, score, verdict, next_move, best=0):
        sequence = []
        points = 0
        spent = set()
        for i,(rival,_) in enumerate(rivals):
            mode = first if i in (0,2,4) else 1-first
            risk = i in tries
            preview = [rivals[i+1][1]] if i<5 else ['FINAL RIVAL']
            if i==5:
                if points>=7:
                    preview.append('Cup secured. Play for points.')
                elif points==6:
                    preview.append('Any win takes the Cup.')
                elif points in (4,5) and mode not in spent:
                    preview.append('Only a triple can win the Cup.')
                else:
                    preview.append('Cup out of reach. Finish strong.')
            sequence.append(bout(i,mode,points,mode not in spent,triple if risk else normal,*preview))
            sequence.append(('round',mode,rival,wins[i],*((True,) if risk else ())))
            if risk:
                spent.add(mode)
            points += (3 if risk else 1)*wins[i]
        order = ('232323','323232')[first]
        badges = [m+'D '+('L' if not won else '+3' if i in tries else '+1')
                  for i,(m,won) in enumerate(zip(order,wins))]
        arcade = sum((3 if i in tries else 1)*wins[i] for i in range(first,6,2))
        sequence.append(pick(verdict,next_move,f'PTS {score:02}',f'BEST {max(best,score):02}',badges,
                             f'ARCADE  {arcade}/5    BALLZ  {score-arcade}/5'))
        return sequence

    count = 0
    for mode in range(2):
        # A safe sweep falls short. A failed triple costs that mode's opportunity.
        for tries, wins, score, verdict in (
                ((),(1,1,1,1,1,1),6,'CUP LOST'),
                ((0,1),(1,0,1,1,1,1),7,'CUP WON'),
                ((2,5),(1,1,0,1,0,1),6,'CUP LOST'),
                ((4,5),(1,1,1,1,1,1),10,'PERFECT CUP'),
                ((0,3),(0,0,0,0,0,0),0,'CUP LOST')):
            run([start,opener(mode)]+play(mode,tries,wins,score,verdict,'FIGHT MODES')+[back])
            count += 1
        # Review a later rival before deciding when to play the remaining triple.
        # Cancel at VS and keep fighting. The point, mode and attempt must survive.
        second = bout(1,1-mode,1,True,triple,'LAU SNOOZE')
        run([start,opener(mode),bout(0,mode,0,True,normal),('round',mode,0,1),
             bout(1,1-mode,1,True,'SCOUT CARD'),
             pick('SCOUT A RIVAL',('3D   BORAL','2D   BORAL')[mode]),
             bout(5,1-mode,1,True,'BACK TO CARD'),pick('SCOUT A RIVAL',None),
             second,('round',1-mode,4,None,True),pick('LEAVE THIS RUN?',None),
             second,('round',1-mode,4,1,True),bout(2,mode,4,True,None),
             pick('LEAVE THIS RUN?','KEEP FIGHTING'),bout(2,mode,4,True,normal),
             ('round',mode,2,1),bout(3,1-mode,5,False,None),
             pick('LEAVE THIS RUN?','LEAVE RUN'),opener(None),back])
        count += 1
    # A rematch resets both attempts. The best completed score stays across
    # opener changes, then expires on leaving Fight Modes.
    run([start,opener(0)]+play(0,(0,1),(1,1,1,1,1,1),10,'PERFECT CUP','REMATCH')+
        play(0,(0,1),(1,1,1,0,1,0),8,'CUP WON','CHANGE OPENER',10)+
        [opener(1,10)]+play(1,(),(0,0,0,0,0,0),0,'CUP LOST',None,10)+[start,opener(None,10),back])
    run([start,opener(None),back])
    return count+2
