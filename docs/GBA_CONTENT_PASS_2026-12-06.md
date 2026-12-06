# BORE GBA — December 6 content and improvement pass

## Start playing

Open `GBA/bore.gba` for the complete game with all seven expansions installed.
`GBA/bore-base.gba` is the base game, and `GBA/bore-creator.gba` is the separate
character creator demo. To choose individual expansions, apply the wanted BPS
files from `GBA/packs/` to this set's base ROM. The seven patches work separately,
together and in any order. Use the ROM and patches from the same set.

This update builds on the December 6 Horde Contracts revision
`586f5e07adfcd5342e8da233f7adcf1b7dfc79ac`. The exact source revision for this
package is in `SOURCE_COMMIT.txt`; file sizes and SHA-256 hashes are in
`MANIFEST.json` and `SHA256SUMS.txt`.

## Eight more things to do around town

Stand next to the venue's counter and press **R**, then select the new activity.
Each is a repeatable counter activity using the existing skill, needs and mood
systems. All eight also work in the base game without expansion patches.

| Venue | New activity | Cost (simoleons) | Main benefits |
| --- | --- | ---: | --- |
| Taco Bore | Cooking Workshop | 12 | Cooking practice, food and social needs |
| Gym | Stretch and Recover | 4 | Body practice, energy and comfort |
| Café | Sketchbook Circle | 5 | Creativity practice, comfort and social needs |
| Bar | Trivia Night | 3 | Logic practice and social needs |
| Library | Study Group | Free | Logic practice and social needs |
| Cinema | Film Discussion | 2 | Charisma practice, comfort and social needs |
| Pool | Aqua Aerobics | 4 | Body practice, hygiene and comfort |
| Skate shop | Board Art Workshop | 8 | Creativity practice and social needs |

Trivia Night opens at **6 PM** and closes at **4 AM**, using the in-game clock.
Activities charge their listed price and apply their normal energy or other
need costs. An unaffordable or closed activity leaves money, needs and progress
unchanged. Existing counter choices and expansion mission action IDs are
preserved, including Moon services and Return to Earth.

## Clearer Horde and Front Line status

The compact status at the top right stays within its own display area, including
large wave counts. Available room determines whether extra infection, squad or
combo information is shown alongside the core wave/lives/enemy status.

During a Horde Contract, the idle center of the top bar shows completed-wave
progress and cure progress where relevant. If floor and switch indicators leave
less room, the display prioritizes the unmet cure goal, then the wave goal.
Interaction prompts, messages and active combo feedback retain priority.

The status string is formatted once per HUD update and reused for change
detection and drawing. This removes duplicate status formatting and enemy
counts on redraw frames. It does not add a continuously flashing timer or new
saved fields.

The six contracts, their presets and their saved medals from the preceding
update remain available. After unlocking Horde Mode, enter its setup from the
BOREZIES! shelf and press **R**. See `HORDE-CONTRACTS.md` for the six objectives.

## Music and story fixes

- Manually starting a Jukebox track updates shuffle history, so the next shuffle
  avoids immediately selecting that same track again when another is available.
- Unlocking a song preserves the identities of the current gameplay song,
  current Jukebox song and previous-track history when visible list rows move.
- The chapter-completion notice for the three HERE TODAY versions appears only
  for the relevant TV Show & Tell reward.

The music catalog, original voice clips and save formats are retained.

## Package and verification

The complete-set workflow builds the full game, base game, creator demo and all
seven patches from one commit. Its checks cover all 128 expansion combinations,
runtime pack headers, patch order and repeated application, suspended expansion
saves, the 54 original GBA voices, and the existing gameplay regressions. New
production-source host checks exercise the eight activity transactions, music
selection and history, story reward notice, and HUD width and redraw behavior.

The workflow also runs the existing mGBA hospital and awakening cutscene smoke
checks before creating the complete-set archive. These checks do not constitute
a complete controller playthrough of every expansion or contract. Physical
hardware performance has not been measured for this revision.

Keep a backup of an existing save before switching ROM releases. The original
main cover, EP1 scene proof and expansion-cover planning material are included
under `Covers/`.
