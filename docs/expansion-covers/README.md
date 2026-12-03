# BORE 1 expansion covers

## Format

Design seven front covers as a North American Game Boy Advance shelf set. Use a square **125 × 125 mm** front as the working print size. A collector’s scan of the GBA edition of *The Urbz* measures 736 × 739 pixels, and the WarioWare archive shows the near-square US format alongside the taller Japanese edition. The 125 mm dimension comes from a measured European-style box template. Check a physical target box before commissioning a full printed run. [The Urbz front scan](https://www.mobygames.com/game/15598/the-urbz-sims-in-the-city/cover/group-16228/cover-38505/) · [WarioWare regional scans](https://cibby.app/games/warioware-inc-mega-microgame-gba/) · [Measured box template](https://github.com/gabuz0me/gb-box-template#what-are-the-dimensions-of-boxes-and-cartridges)

| Production spec | Working value |
| --- | --- |
| Trim and aspect ratio | 125 × 125 mm, 1:1 |
| Bleed | 3 mm per edge, 131 × 131 mm artwork |
| Raster at 300 ppi | 1,476 × 1,476 px at trim, 1,547 × 1,547 px including bleed |
| Safe area | Keep titles and faces at least 5 mm inside the trim |
| Digital cover | 1,500 × 1,500 px, sRGB PNG, trimmed edges |
| Proof | Print the layout at 100%. Check its 50 mm ruler, then judge the title again at 96 × 96 px. |

The left rail, lighting and lettering carry the period reference. Start with a 20 mm silver rail, a small EP number, the existing gold BORE wordmark and a distinct pack title. Use “BORE EXPANSIONS” on the rail. Give each illustration one action or object that still reads when the title is covered. Keep all lettering and the wordmark on editable layers. [Print-size layout sheet](front-layout.pdf) · [Existing BORE cover](../../tools/cover_bore_gba.jpg)

## Art direction to try first

The original BORE cover already gives the series its own look: a close-up photograph, hard flash, a silver platform rail and gold pixel lettering at the bottom. My first choice is to **stage or photograph one real prop per pack and composite in the game’s Bore characters**. A piece of split hedge, for instance, gives the suburban war its scale and its punchline in one image. Recompose each subject on the square canvas so faces and props retain their proportions.

A second treatment would use painted, airbrushed character art with the same type and rail. Try both on EP1. The photo version should feel like someone took office supplies into orbit. The painted version should sell the same joke from across a shop aisle. Pick the family treatment from those two proofs before producing seven finals.

## Seven front-cover concepts

| Pack | What goes on the front | Colour and composition |
| --- | --- | --- |
| EP1 · **BORE-OUT MAN!** | A Bore in a space helmet reaches for a drifting coffee mug. The office’s crumpled astronaut-recruitment flyer is caught under the mug handle. | Midnight blue and cold cyan. The mug and glove nearly touch across a band of black space. |
| EP2 · **BOREZIES!** | Two huge hands meet in a high five. The grey-green Bore on the receiving end cracks a grin as the bored horde shuffles up the cul-de-sac. | Sour lime and asphalt grey. A warm handprint is the only bright spot on the recovering Bore. |
| EP3 · **WORLD WAR BORE** | A Bore in uniform kneels on a spotless lawn, holding the severed end of the hedge. A ruler and a perfectly straight strip of missing hedge explain the grievance. | Olive, straw and fresh leaf green. Shoot from lawn height so the gap cuts straight through the horizon. |
| EP4 · **BORTUA FIGHTER** | The chrome sphere-headed boss BORAL fills the foreground. A blocky challenger and the arcade cabinet are reflected across his face. | Lacquer red, chrome and amber. One circular chrome head gives this pack a silhouette of its own. |
| EP6 · **THE LAND BOREFORE TIME** | A giant Bore’s thumb and forefinger lower the final stone onto a castle. The tiny settlers below have brought an absurdly small wheelbarrow. | Moss green and pale sandstone. Use a low angle from the settlers’ eye level, with the hand breaking the skyline. |
| EP7 · **BOREagotchi!** | A scuffed translucent keychain fills the frame. The pixel pet begs from its screen while the real pet behind it noses the owner’s wrist. | Candy pink and two-tone LCD green. Shoot close enough to see scratches on the shell and the real pet’s eye at one edge. |
| EP8 · **BOREpilogue** | A cardigan sleeve, a retirement wristwatch and the last slice of cake. A younger Bore looks out from the corner of an open family album. | Faded plum and warm amber. Compose it as a quiet tabletop photograph and let the watch face catch the light. |

The public pack titles and numbers follow the seven shipped BPS files. EP6 uses the full release title on the cover and “BOREFORE TIME” on the in-game shelf. The concepts draw on the actual missions, including the recruitment flyer, the curative high five, the hedge dispute, BORAL, kingdom construction, the jealous pets and retirement. Props and staging are proposed cover imagery. [GBA pack definitions](../../tools/make_packs.py) · [Campaign text and shelf data](../../source/expand.h)

## First proof and handoff

1. Make two EP1 thumbnails with identical type and rail. Compare the photographed prop treatment with the painted treatment at shelf size.
2. Take the selected treatment through one full-size EP1 proof, then test EP6’s long title and EP8’s quiet scene in the same layout.
3. Lay all seven thumbnails in shipped order. Cover the titles and check that each pack can still be identified from its silhouette, prop and colour.
4. Deliver one layered master per pack, a trimmed sRGB PNG for emulator libraries, and a print PDF with bleed and the printer’s requested colour profile. Name the exports with the shipped EP number and pack slug.

## Native-scene EP1 proof (GBA improvement pass)

The user provided original square BORE-OUT MAN artwork; preserve it without overwriting. The revised proof uses the real EP1 spacewalk background and astronaut sprite from source/space.h, and stages a panel repair instead of a posed portrait. `python tools/render_bore_gba_covers.py --out build/gba-covers` generates the 1500 × 1500 proof and copies the original main-game cover unchanged. This is a source-derived illustration, not a captured screenshot or a finished set of seven new covers. CI bundles the base and EP1 proof with matching full/base/creator ROMs and seven BPS files after all tests. The six other packs' covers remain design plans.
