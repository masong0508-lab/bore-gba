"""Native CGRAM day/night palette banks, HUD palettes are deliberately separate."""
from iso_art import PAL,ACTOR_PAL
from live_furniture_art import HIGHLIGHT_PAL

def tint(palette,phase):
    # Preserve the transparent entry. 5-bit channel multipliers and offsets
    # avoid washing out dark tones; each phase is independently authored.
    if phase==2:return tuple(palette)
    factors={0:((64,72,90),(0,0,1)),1:((100,84,72),(2,1,0)),3:((86,74,94),(1,0,1))}
    scales,bias=factors[phase];out=[]
    for i,v in enumerate(palette):
        if not i:out.append(v);continue
        c=[min(31,((v>>s&31)*f+50)//100+b) for s,f,b in zip((0,5,10),scales,bias)]
        out.append(c[0]|c[1]<<5|c[2]<<10)
    return tuple(out)

PHASE_PALETTES=tuple(tuple(tint(p,i) for p in (PAL,ACTOR_PAL,PAL,HIGHLIGHT_PAL)) for i in range(4))
