# BORE 1.5 — native player-save candidate

This **experimental, separately linked** GBA edition is not the fixed December 9 EP4–9 patch set. It builds the current native life engine and the actual Last Tram episode together, using the original seven native pack slots. It does not yet integrate the newer optional EP4–8 binary updates or the separate Night Shift patch. Keep the verified all-nine-pack Location Continuity Edition as the playable fallback.

## Entry and saving

1. Open a saved player life, not the title creator or test map.
2. Pause → Story → LAST TRAM / BORE 1.5.
3. A begins or continues the saved trip; Select can import an existing eight-character card. Use the active character's look.
4. Open Notes on the waterfront with Start and press Select to return to the main life. This checkpoints the trip in the live player file state.
5. Use the normal SAVE GAME action or the existing save-on-leave flow. The native save policy, slot allocation and error handling are unchanged.
6. Reload the player and choose CONTINUE LAST TRAM. A fresh trip can be chosen with confirmation. Cancelling before a checkpoint leaves the previous card intact.

The card records episode day, phase, cash, friendship, pet/furniture progress, ranks, ending and return stop. The current player appearance overrides the stored appearance on entry. The card belongs to the player save, so it follows that household when changing the controlled Sim, and is not shared between different player files. Episode money and Jo/Rex relationships remain episode-local; they are not native household money or relationships.

## Compatibility and test limits

The optional 'V' player chunk contains one version byte and eight checked travel-code characters. No battery address range is reserved or overwritten. The game uses the ordinary save-slot sizing, checksum and allocation. Missing chunks are valid older saves and start a new trip. Duplicate, malformed or wrong-version chunks reject that player-file load before applying it. Older readers skip unknown chunks; saving a native candidate file in an older edition can discard its trip card. Back up your battery and keep a manual travel code.

The optional build is `make native-ep9`. It produces `bore-native-ep9.gba`, a matching base variant, and its matching seven native BPS patches. It cannot accept patches built for the December 9 ROM; do not mix the two sets. The separate workflow includes host card and wrapper tests, inherited save/lineage/neighborhood tests, memory budgets, all original voices, pack split roundtrips and the compiled ARM episode entry fixture. Whole-game real-emulator power-cycle save/reload and physical cartridge QA remain necessary before promoting the native candidate.

## Verified fallback

- [Complete EP1–9 Location Continuity Edition](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937306/artifacts/16489755152)
- [Upgrade from Depth Edition](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937306/artifacts/16488881460)
- [Individual EP4–9 patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937306/artifacts/16488403749)
