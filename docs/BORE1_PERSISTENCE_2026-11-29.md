# BORE 1 GBA goal and lineage persistence

The November 29 continuation fixes two reproduced collisions and the 16-bit
goal masks that did not cover the game's 48-lot neighborhood limit. These are
current GBA changes; the historical V15/PR102 cartridges and their patches
remain unchanged.

## Current allocation

| Record | Inclusive bytes | Compatibility |
| --- | --- | --- |
| SRAM chip-probe backup | 4880–4883 | Imports the original `SK` at 4840 when it is not ambiguous with a valid old goal ledger. |
| Goal migration markers | 4884–4887 | Distinguish new goal/gap records from stale household bytes; outside original household, lineage and goal records. |
| Four-goal town ledger | 6800–6898 | Three towns; five six-byte masks per town, including visited lots; imports valid `GV` at 4825. |
| Gap-goal town ledger | 6899–6925 | Three towns; one six-byte mask per town; imports valid `G2` at 4976. |
| Family lineage | 7000–7388 maximum | Twelve original-size entries; versioned `L2`; imports valid `LN` at 7100 after reading all of it. |
| Lineage migration marker | 7389–7390 | Prevents stale legacy fallback after a damaged current header or an intentional clear. |
| Next independent block: stash | Starts at 7440 | No lineage writes may reach it. |

The current `HD` household ends no later than 6698. Older valid households
can be larger: maximal H7 reaches 7028, H8 reaches 7262, and H9 reaches 7119.
They are not safe to copy verbatim into the active household area beside the
new ledgers. Household import now decodes from the validated source and emits
the established current format. The ordinary current-format capacity and
existing legacy member-conversion policy are unchanged.

On startup, a valid older active household owns its entire declared extent.
Apparent goal or lineage signatures inside that extent are not independent
records. The conversion invalidates only overlapping record signatures after
decoding the household. A genuine historical lineage beyond that household's
boundary remains available for migration. External slot and bank imports
preserve the active ledgers because they never copy those oversized bytes
across them.

An older game may already have replaced a large household with a shorter `HD`
record, leaving valid-looking goal or lineage tags in the unused tail. The
separate migration markers distinguish that residue from records this version
actually wrote. A recognized but damaged current ledger fails closed instead
of falling back to obsolete original progress. Startup imports the original
lineage immediately after household normalization, before Continue can write
stash or expansion state over the old lineage tail.

Household-bank restore validates the full payload, member stage/aspiration/UID
fields and allowed historical layout before changing active look/save bytes or
deleting the bank record. A failed restore preserves the active state and its
source. Successful restoration uses the loaded member floors for the final
save even when the multifloor display option is off. The family-life variant
from PR26 has a distinct 66-byte packed member appearance and an optional
authenticated 16-byte `FY` bank trailer. Its family state is decoded directly
from that source, without overwriting the live legacy annex at 4976.

## What the tests prove

Run from the repository root:

```sh
python3 tools/test_skategap.py
python3 tools/test_skategoals_save.py
python3 tools/test_lineage_save.py
```

The tests compile production C routines with a host compiler. They exercise
gap distance and actual payouts/UI amounts, all 48 lot indexes under undefined
behavior checks, one-time rewards across reloads, three-town history,
checksummed legacy import and corrupt records, boot-probe slot bytes, the
old family-age annex, and active/slot/player/household-bank imports. The lineage
test uses all twelve entries, kin links and eviction, plus distinct neighboring
stash and expansion bytes. Recognized corrupt current data fails closed;
new-player clear survives a restart and does not revive the original ledger.
The bank checks reread the saved household after the actual final switch write,
exercise both floor-option settings, and reject malformed sources without
publishing partial state. Authentic PR26 appearance, age and family data are
checked against the original writer. A separate startup/Continue regression
executes the stash and expansion writes that previously destroyed old lineage.

The original bugs were reproduced before the fixes: the goal ledger destroyed
the boot backup and was invalidated on restart, lots 16 and above lost progress,
32-and-above shifts were undefined, and a full lineage changed adjacent records.
The same expectations pass on the updated code. ROM linking, exact original
voice playback-pointer checks and expansion combinations are still required
by the GBA build workflow.

## Limits

Only valid surviving historical data can be imported. These changes cannot
reconstruct a ledger or slot byte already overwritten by an earlier version.
The SRAM and flash commit policies remain as implemented by the existing
save-chip driver. The overlapping lineage relocation is not an atomic SRAM
journal, so a power interruption during that migration can still lose it.
Physical-cartridge tests have not been performed for this checkpoint.
