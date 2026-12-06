# EP2 — Horde Contracts and pack independence

Verified contracts baseline `586f5e07adfcd5342e8da233f7adcf1b7dfc79ac`: [all four GBA jobs](https://github.com/masong0508-lab/bore-gba/actions/runs/47706659274) passed, including the [complete set](https://github.com/masong0508-lab/bore-gba/actions/runs/47706659274/artifacts/16012265516). All original five BOREZIES! missions, 100-wave/endless modes, enemy themes, ten perks, 14 mutators and Front Line remain available.

After unlocking Horde Mode, enter its setup from the BOREZIES! shelf and press R. Six curated finite runs reuse all six actual arenas:
| Contract | Goal |
| --- | --- |
| Cul-de-sac Call | 5 waves, 12 cures, fun only |
| Pub Closing Time | 6 waves, one life |
| Lab Containment | 8 waves, 20 cures, tough foes |
| Arcade Rematch | 10 waves, including Patient Zero |
| Scrapyard Rescue | 7 waves, 10 cures, one survivor when room permits |
| Car Park Lockdown | 12 waves, faster/tougher foes, no supply drops |

The December 6 content pass adds live objective feedback in the idle center of
the top bar: `W` is completed waves and `C` is cures, each followed by its target.
For example, `W3/8 C12/20` means three of eight waves cleared and twelve of twenty
cures. With both floor and switch badges present, the smaller space prioritizes
an unmet cure objective and then completed waves. Prompts, notices and combo
feedback take priority; progress returns when the message area is idle.

Each uses an explicit fixed preset, not merely a label. Clear its last wave and satisfy its cure objective to earn its separate saved medal. Replay freely; no normal horde/Front Line record credit, no money exploits, no new save allocation. HZ flags bits 0 and 1 retain the two original 100-wave wins; bits 2–7 retain six medals in the original checksummed 21-byte record. Save the original custom settings during the contract and restore them on exit/reset. Existing campaign progress gets explicit abandon confirmation, and is only cleared after visitors are available. Normal 100-wave victory is not affected.

Cross-pack functionality: validate EP1 launch/training/job/fuel/funding and EP4 arcade entry before payment or objective credit; allow base services, sparring and return to Earth for a save stranded on Lunrado. Suspend EP7's saved pet aging, need beeps and self-menu while uninstalled without erasing its record. Defend alternate mode entry for EP4, EP6 and EP7. Continue all 128 pack subsets, all duplicate applications, 54 original voices, save checks and complete-set workflow. New production-source host tests cover preset bounds, objective failures, earned-medal bits, replay, setting restoration and action gating. Full emulator playthroughs for all new contracts and real hardware performance are outstanding.
