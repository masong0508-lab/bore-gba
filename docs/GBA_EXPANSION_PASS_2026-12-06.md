# BORE GBA — expansion side-game and music pass

This pass focuses on the seven GBA expansions, particularly BOREagotchi,
THE LAND BOREFORE TIME and BOREZIES. The package's `SOURCE_COMMIT.txt` identifies
its exact source; `MANIFEST.json` and `SHA256SUMS.txt` identify the shipped files.

## BOREagotchi: another game and a safer, lighter display

Open **THE HANDHELD → PLAY → HEARTBEAT**. Press **A** while the moving dot is
inside the box. The box narrows and the dot speeds up over five rounds. Win
three rounds to earn the existing play reward: one happiness point, up to four,
and one less weight, down to one. A finished game counts toward PLAY mission
tasks; cancelling does not.

**WHICH WAY?** and **COPY CAT** remain available. All three games accept
**B / START** to cancel, including their watch/result pauses. HEARTBEAT rounds
time out, and holding A cannot automatically win successive rounds.

The CHILL BORE adult sprite had only thirteen initialized entries in a
fourteen-row table. Drawing it could dereference a null row. The missing empty
row is restored. A replacement pet is now saved and shown as an egg immediately
after the previous pet leaves, with the new message displayed on that frame.

The 512-byte dot grid becomes a 64-byte bitmap. A second 64-byte bitmap remembers
the displayed frame, so unchanged dots need no drawing. Full repaint still
occurs after screen/background replacement or a dark/light palette change.
There are no new pet save fields; the existing 20-byte record, forms and
missing-pack time suspension remain intact.

## THE LAND BOREFORE TIME: direct staffing and reliable deliveries

Select **NUBBIN** mode and press **A** at a finished empty workplace to assign
a free worker immediately. The existing reserve of Nubbins for hauling remains
in force. A on an employed worker still lifts it for transfer; carrying it
across a day change now reserves its staffing place so the automatic staffing
pass cannot consume that place first.
The same reservation travels with a staffed workplace lifted in MOVE mode,
including the immediate carrier census.

The advisor distinguishes an empty job that can be staffed from a realm that
needs more population. Resource warnings now scan the same clipped 14×14 area
as gathering, including reachable boundary cells, instead of incorrectly
reporting some sites as exhausted.

When every allowed carrier is busy, the hauling matcher avoids fruitless
source and route searches. In the focused saturated-fleet fixture, 1,000 calls
fall from **42,000 matching checks and 16,200 route probes to zero**. Carriers
continue walking and new deliveries start when capacity becomes available.

A longer simulation test also exposed a route-cache ownership bug: searching
for a nearer storehouse could evict the map for the currently selected farther
storehouse. Candidate maps are now held until dispatch makes its real claim.
The realm schema, building IDs, worker capacity and sixteen mission bits remain
unchanged.

## BOREZIES and Front Line: survivors help the objective

In **FUN ONLY**, or while an active contract still requires cures, a survivor's
knockout leaves the Borezie dazed for a cure instead of killing it. The message
**SURVIVOR SETS UP A CURE** makes the opportunity visible. Other survivor
knockouts retain kill scoring and promotion progress.

Friendly recruits no longer surrender as enemies. Knocking out your own
recruit records a friendly loss rather than an enemy kill. The same ownership
checks cover Horde and the independently installed WORLD WAR BORE Front Line.

Enemy attack delays are calculated at spawn and stored in an existing byte
that only allies otherwise use. A fixture running 10,000 in-range hostile
updates reduces repeated speed calculations from **10,000 to zero**, with the
same **142 bites and 143 wind-up groans**. The formula is checked across 959,904
wave, mutator and rank cases. This is a measured reduction in repeated work,
not a claim of a measured whole-game FPS increase.

The original story missions, fourteen mutators, six finite contracts, existing
medal IDs and 21-byte Horde record remain intact.

## Songs and the final expansion

See **EXPANSION-SONGS.md** in this set for the full seven-pack table and exact
requirements. The requested rewards are now wired into pack completion:

- BOREZIES: **STAGED THE FULL PERFORMANCE**, after all five missions.
- BOREagotchi: **OHIO HOE**, after all fifteen missions.
- THE LAND BOREFORE TIME: **HOT DAMN**, after all sixteen missions.
- BOREPILOGUE: **CORPORATIONS (YOU'RE WINNER)**, **DUCK & COVER** and
  **HERE TODAY (MISSY'S SONG)**, after all twenty missions.

BOREPILOGUE silently awards its songs, runs a full-song closing roll to
CORPORATIONS, then plays WORTHLESS CLOUDS in a second roll. B / START returns
early; the completed pack page provides a replay entry. Valid older completed
saves are credited automatically and earned songs survive pack removal.

EP1, EP3 and EP4 retain their content and have no dedicated song allocation.
The existing TV finale remains an alternate unlock for Missy's Song. Original
arrangements stay secret. No base campaign or ordinary simulation goals change.

## Package and verification boundaries

Use **GBA/bore.gba** to play with every expansion installed. Alternatively,
apply the desired matching files in **GBA/packs/** to **GBA/bore-base.gba**.
The seven fixed slots and pack IDs are preserved, including EP6's pack ID 7;
ID 6 remains the base game. The creator demo is included separately.

The release workflow rebuilds the full ROM, base ROM, creator and all seven
patches together. Existing gates cover exact pack headers, all 128 patch
subsets, order and repeat application, runtime installation gates, suspended
mission/pet saves and all 54 original voices. Focused production-C suites cover
the new games, rendering, workforce, logistics, combat and music rewards.

The inherited mGBA smoke tests cover the hospital and awakening sequences.
They are not a complete playthrough of every expansion or a physical-console
performance certification. The side-game fixtures measure exact state,
pixels and operation counts at controlled host boundaries. SNES and the other
games in the repository are outside this pass.

### Host test reliability

The af9474d7 baseline's hosted venue fixture exited with repeated ASan
DEADLYSIGNAL messages and no diagnostic stack; eight local venue runs and
300 minimal sanitizer startup trials did not reproduce it. This release logs
the hosted compiler/runtime identity and opts Linux CI fixtures into
`-fno-pie -no-pie` through `BORE_HOST_SANITIZER_FLAGS`. Default local runner
behavior is unchanged when that variable is absent. ASan, UBSan and fail-fast
checks remain enabled; there are no retry-on-failure wrappers.

This is defensive mitigation for a documented class of PIE/address-space
collisions, not a confirmed diagnosis of that particular failure. See
[LLVM's allocator-placement correction](https://reviews.llvm.org/D148280).
The exact new commit must still pass the authoritative workflow.
