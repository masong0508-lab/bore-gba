# M46 individual household simulation candidate

Extends M45 without a separate house hub or playable prison. The player plus seven companions remain the eight-person household limit, below the global ten-visible-person ceiling. No additional visible actors are introduced. Each companion has independent food, rest, cleanliness, fun and friendship values (0–8). Defaults: 8,8,8,8,1.

START, Y (My Sim), X (Housemates). Up/Down select a companion. A chats (one player rest, +1 friendship and fun, capped at eight); X shares a meal (one Jene, fills food to eight). Full friendship/food rejects redundant spending. Interactions require the owned residence; inspection elsewhere works. B returns. Last self-care is NONE, MEAL, REST, WASH or PLAY. Existing invites initialize the new companion only.

One active companion per eligible life-clock turn, round-robin. Normal updates every second eligible quantum, Fast every eligible quantum, Slow uses inherited skip behavior. Off and paused time stop updates; combat is excluded. Each turn drains four needs and restores at most one urgent need below three to six, in food/rest/wash/fun order. Self-care does not spend cash. This is bounded statistical autonomy, not individual navigation, aging or full GBA parity.

Save Game persists 35 numeric bytes in a 38-byte optional, checksum-bound household extension at offsets [281,319) of each existing neighborhood slot. Magic is committed last. Missing/corrupt records independently default; M44/M45 batteries remain readable, and M45 can still read existing life, career and justice fields. Transient selection, cadence and self-care labels reset on load. WRAM $01AD–$01DA; new UI tables in the existing $208000 physical ROM page. Existing audio and non-UI banks unchanged. Stock 4 MiB, experimental SA-1 8 MiB; free bank-zero code bytes 1912/1127.

## Build and checks

```
python snes/bore1/milestone46/build_milestone46.py --out-dir build/m46
python snes/bore1/milestone46/test_milestone46.py -v
for group in growth flow geometry legacy audio zoom pan dense towns saves; do
  python snes/bore1/milestone46/verify_m46.py "$group" --out-dir build/verification || exit 1
done
```

Local: five focused tests pass on both mapper models; growth, flow, geometry and legacy pass. The 401 recovered files and both M45 hashes reproduce. Other inherited suites were not completed locally. M45 passed all 11 build/model jobs and regular GBA/SNES workflows, but failed the three Snes9x bank-counter routes because the controller test stopped at (15,12), two cells from the counter. M46 corrects the approach to (15,11) and adds both boundary and new household controller checks. Hosted M46 full-system gates are pending; M44 remains the verified fallback. No physical hardware FPS claim.

ROM SHA-256:
- Stock: 2615ce4b369d1f9ba97c6d10590c2888bdac02852955dd501557b74309b18a63
- SA-1: 75c6c6c789bdc4d5b74cfdc1cba82c60590587146cce6b4adedf2f2333d06b8e

Next: reclaim bank-zero capacity, then implement actual companion movement and activities, distinct relationships and further career/family/skating mechanics. Keep all prior milestones and the original six songs and voices.
