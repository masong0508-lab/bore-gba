"""BOREpilogue. Contextual journal + a twenty-page story thread on the Dec 9 ROM."""
import ast
from pathlib import Path
import re
import struct

START = 0x1a60000
TABLE = START + 0x1134
HOOK = START + 0x56e
PICK = START + 0x5000
STRINGS = START + 0x5100
STORY = START + 0xa000
CART = 0x8000000
TASKS = 0x0203c696

# Ordered by the original task bits. A completed visit or legacy flag must never
# send the player straight back to a venue they've already visited.
EARN = ('Build net earnings since chapter start.', 'Spending cuts into the amount below.')
VISIT = ('Invite a guest to your own home.', 'A trip to their place will not count.')
ROOM = ('Get the room score up to 80.', 'Try adding lights and decorations.')
STUDY = ('Use the library counter and pick STUDY.', 'Study Group is a different activity.')
def friends(n):
    return (f'Make {n} friends in town.', 'Check the friendship total above.')
def social(verb):
    return ('Open the social menu with a neighbor.', 'Choose ' + verb + '.')
HINTS = [
 [('Do one shift at your job.', 'Your pay also counts toward earnings.'), EARN],
 [('At the pool, choose CANNONBALL.', 'Plain laps will not do it.'),
  ('Watch a movie at the cinema.', 'Save the discussion for later.'),
  ('Sing karaoke at the bar.', 'The nightclub has a different menu.')],
 [('Plant the seeds in a planter.', 'Harvest once the crop is ready.'),
  ('Read a book at home.', 'The planter can wait while you read.')],
 [VISIT, social('FLIRT')],
 [('Bring the household up to three.', 'Visitors have to move in to count.'), ROOM],
 [social('SAY SORRY'), friends(3)],
 [STUDY, ('Pick READ A NOVEL at the library.', 'It builds Creativity, too.'),
  ('Reach level 3 in Creativity.', 'Read more novels at the library.')],
 [('Order an OAT LATTE at the cafe.', 'The latte costs 4 simoleons.'),
  ('Go to Taco Bore from 6 PM to 4 AM.', 'Order FOURTH MEAL for 8 simoleons.'),
  ('Visit the nurse at the hospital.', 'Choose A CHECKUP for 20 simoleons.')],
 [('Stay on the ground floor at night.', 'Give your old boss a chance to visit.'),
  ('Find a bed and go to sleep.', 'The ghost can work the night shift.')],
 [friends(5), VISIT, ('Use the stereo at home.', 'Put a record on for the guests.')],
 [EARN, STUDY, social('COMPLIMENT')],
 [('Pick SWIM LAPS at the pool.', 'Save some energy for spin class.'),
  ('Take spin class at the gym.', 'Stay at the gym for the shake.'),
  ('Order a PROTEIN SHAKE at the gym.', 'It costs 4 simoleons.')],
 [friends(6), VISIT, social('HUG')],
 [('Visit the pool.', 'Just arriving counts this time.'),
  ('Visit the cafe.', 'You can keep your coffee money.'),
  ('Keep playing until the day changes.', 'A night of sleep can pass the time.')],
 [('Take your board to the skate park.', 'Find a ramp for the next two tasks.'),
  ('Ride a ramp and catch air.', 'Get ready to land a combo.'),
  ('Link tricks in a single run.', 'Land the combo to make it count.')],
 [('Go to the lounge for bingo night.', 'The next two tasks are social moves.'),
  social('ARGUE to dispute the call'), social('JOKE to charm the caller')],
 [('Go to the grocery checkout.', 'Buy GROCERIES FOR HOME for 40.'),
  ('Have something to eat.', 'Buying the ingredients is only prep.'), VISIT],
 [EARN, ROOM, friends(7)],
 [social('HUG'), social('COMPLIMENT'), ('Head back to your own lot.', 'Use A here if GO TO HOME is shown.')],
 [('Grow into an elder.', 'Make sure aging is on as days pass.'), EARN, friends(8)],
]
DONE = ('All tasks checked off.', 'Return to life to finish the chapter.')
# A new last page after each existing outro. Retain all original lines,
# milestones, completion bits, payouts, and both unabridged song rolls.
PAGES = [
 "At eight the next morning, your new gold watch rings. You put it in the sugar bowl. At eight oh one, the sugar starts to sing.",
 "The karaoke host calls. Your watch is still on his stage. It got a better score than you did.",
 "A bean comes up beside the planter. You measure it against the watch strap. On Friday it is a buckle tall.",
 "Your old flame turns the watch over. There is a dent in the back. They remember the desk you made it on.",
 "The new house rule is breakfast at eight. By the end of the week, three spoons are waiting beside the sugar bowl at seven fifty.",
 "The feud began over a borrowed clock. You find it in the hall cupboard with a note in your own handwriting. Oops.",
 "You write a whole page about the dent. You cross out the name. You put it back.",
 "The nurse asks how long you have had that ticking in your chest. You take the watch out of your shirt pocket.",
 "In the morning the hands point to five. Under the watch is an overtime slip, signed in a very familiar hand.",
 "At midnight the band stops. The watch supplies the beat. Somebody dances right through breakfast.",
 "Under the line about the armchair you add a little clause. Whoever gets the watch must keep the dent.",
 "The watch survives the pool. For two days a single bubble makes the trip from six to twelve and back.",
 "In the class photo, a kid in the back row is holding up two fingers behind your head. They do it again for the new one.",
 "The sun leaves a pale band around your wrist. A small child asks how you got a stripe. Practice, you say.",
 "A kid times your run. Nine seconds. The story takes you twenty minutes to tell at dinner.",
 "Maureen calls to ask if your watch is fast. You tell her it has been five minutes fast for forty years. She writes this down.",
 "You turn the recipe over. There it is, in pencil. Let it stand for one song. You put the watch away.",
 "A little parcel arrives. Inside is the clock from the hall, fixed at last. A note says to bring it back whenever.",
 "You set the clock on the front porch. Soon half the street is stopping by to tell you it is five minutes fast.",
 "At eight the next morning the watch rings. You lift the lid of the sugar bowl. There are three spoons waiting. You put the kettle on.",
]

def measure():
    font = (Path(__file__).resolve().parents[2]/'source/fontdata.h').read_text()
    chars = ast.literal_eval(re.search(r'^#define FNT_CHARS (.*)$',font,re.M)[1])
    adv = re.search(r'fa_s\[\d+\]=\{(.*?)\}',font,re.S)[1]
    widths = dict(zip(chars, map(int,re.findall(r'\d+',adv))))
    widths[' ']=3
    return lambda s: sum(widths[c] for c in s)

def story_lines(s, width):
    lines = ['']
    for w in s.split():
        candidate = (lines[-1]+' '+w).strip()
        # The original wrapper only measures the first 54 bytes.
        if width(candidate[:54])>204:
            lines.append(w)
        else:
            assert len(candidate)<=54, candidate
            lines[-1]=candidate
    assert len(lines)<=8 and ' '.join(lines)==s
    return len(lines)

def choose(ch, flags):
    return next((h for i,h in enumerate(HINTS[ch]) if not (flags&(1<<i))), DONE)

def apply(rom):
    # Replace only the journal lookup. Existing font calls, earnings
    # arithmetic and bounds, and checks before the lookup remain in place.
    assert rom[HOOK:HOOK+12].hex()=='6a22012315004543714f714e'
    assert struct.unpack_from('<I',rom,START+0x748)[0]==TASKS
    assert rom[TABLE:TABLE+14]==b'THE GOLD WATCH'
    assert rom[PICK:START+0x10000]==b'\xff'*(0x10000-0x5000)
    width=measure()
    longest=0
    cursor=STORY
    assert len(PAGES)==len(HINTS)==20
    for ch, page in enumerate(PAGES):
        page=page.upper()
        addr=TABLE+ch*404
        assert len(HINTS[ch])==sum(bool(rom[addr+272+40*i]) for i in range(3))
        for flags in range(8):
            a,b=choose(ch,flags)
            for i,line in enumerate([a,b]):
                longest=max(longest,width(line))
                assert width(line)<=208 and len(line)<53,(ch,line,width(line))
                pos=STRINGS+106*(ch*8+flags)+53*i
                assert pos+53<=STORY
                rom[pos:pos+53]=line.encode('ascii').ljust(53,b'\0')
        story_lines(page,width)
        ptr=struct.unpack_from('<I',rom,addr+400)[0]-CART
        assert 0<ptr<len(rom)
        old=rom[ptr:rom.index(0,ptr)]
        new=old+b'|'+page.encode('ascii')+b'\0'
        assert cursor+len(new)<START+0x10000
        rom[cursor:cursor+len(new)]=new
        struct.pack_into('<I',rom,addr+400,CART+cursor)
        cursor=(cursor+len(new)+3)&~3
    # Thumb-1: r5 = 106 * (chapter * 8 + (exTk & 7)), r7 = rows.
    # The function has already saved lr. r6 holds the original text callback.
    text_fn=struct.unpack_from('<I',rom,START+0x740)[0]
    assert text_fn==0x0300072d
    code=struct.pack('<12H3I',
        0x4a05,0x7812,0x2307,0x401a, # ldr r2,=exTk / ldrb r2,[r2] / movs r3,7 / ands
        0x00c5,0x18ad,0x226a,0x4355, # lsls r5,r0,3 / adds r5,r5,r2 / movs r2,106 / muls
        0x4f02,0x4e03,0x2301,0x4770, # ldr r7,=rows / ldr r6,=text / movs r3,1 / bx lr
        TASKS,CART+STRINGS,text_fn)
    rom[PICK:PICK+len(code)]=code
    offset=PICK-HOOK-4
    struct.pack_into('<6H',rom,HOOK,0xf000|(offset>>12),0xf800|((offset>>1)&2047),*([0x46c0]*4))
    return dict(chapters=20,extra_outro_pages=20,journal_objectives=sum(map(len,HINTS)),
                combinations=160,max_hint_pixels=longest,original_tasks_and_rewards=True)

def verify_gameplay(rom):
    """Run the actual updated journal through to both original draw calls."""
    from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB
    from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R4,UC_ARM_REG_R6,UC_ARM_REG_SP,UC_ARM_REG_PC
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    u.mem_map(CART+START,0x40000)
    u.mem_write(CART+START,bytes(rom[START:START+0x40000]))
    u.mem_map(0x02000000,0x40000)
    u.mem_map(0x03000000,0x8000)
    count=0
    for ch in range(20):
        for flags in range(256):
            u.mem_write(TASKS,bytes([flags]))
            u.reg_write(UC_ARM_REG_SP,0x3007000)
            u.reg_write(UC_ARM_REG_R0,ch)
            u.reg_write(UC_ARM_REG_R1,CART+TABLE+404*ch)
            for begin,end,msg in [(0x550,0x584,choose(ch,flags)[0]),(0x588,0x598,choose(ch,flags)[1])]:
                u.emu_start(CART+START+begin+1,CART+START+end,count=60)
                assert u.reg_read(UC_ARM_REG_PC)==CART+START+end
                assert u.reg_read(UC_ARM_REG_R4)==CART+TABLE+404*ch
                assert u.reg_read(UC_ARM_REG_R6)==0x0300072d
                raw=bytes(u.mem_read(u.reg_read(UC_ARM_REG_R2),53)).split(b'\0')[0]
                assert raw.decode('ascii')==msg
                count+=1
    return {'thumb_hint_lines':count,'chapters':20,'task_bytes_per_chapter':256}
