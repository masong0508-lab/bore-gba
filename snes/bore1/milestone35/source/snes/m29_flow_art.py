"""M29 reuses M28's native tile art. New details page reuses existing
buttons and solid panel tiles, so no additional resident VRAM is needed."""
import struct,functools
from m28_flow_art import assets as previous, COUNTS as OLD_COUNTS, PAGES
from build_prototype import tile
COUNTS=OLD_COUNTS+(2,)
@functools.lru_cache(maxsize=1)
def assets():
    maps,art,pal=previous();pages=[list(struct.unpack_from('<1024H',maps,i*2048)) for i in range(11)]
    # Reuse the original exit panel, the "NEW PLAYER" button and the
    # "BACK" button. All three are already baked, flip-deduplicated tiles.
    a=pages[10].copy(); play=pages[2]; quit=pages[10]
    a[9*32:11*32]=play[11*32:13*32]
    a[11*32:13*32]=quit[13*32:15*32]
    # The interior well uses the same solid dark panel tile as M28.
    # Text below uses original native font, gold labels and white body text.
    def put(x,y,s,p=7):a[y*32+x:y*32+x+len(s)]=[tile(c)|(p<<10) for c in s]
    for y in range(13,26):put(2,y,' '*28)
    put(2,7,'     EXPANSION DETAILS      ')
    put(3,13,'STORY CAMPAIGN',7)
    put(3,16,'MISSION GOALS',7)
    put(3,21,'A NEW LIFE STARTS IF CHOSEN',6)
    put(3,23,'EXISTING SAVE IS KEPT',6)
    return maps+struct.pack('<1024H',*a),art,pal
