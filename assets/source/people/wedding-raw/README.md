# The wedding party's own clips (the user, 2026-12-17)

The scene gone through (`docs/part-11-round-3-log.md`, "The party into the chapel"); start pictures from the game's own sheets (`sets.py`, `sets2.py`), the planner on flat green with the tray a flat magenta shape, the couple on flat blue.

| What | Job | |
|---|---|---|
| The planner with her hands under the tray (`edit_image_pro_flash`, 5) | `dd31546b-f3fd-4260-ab04-aee58c30583b` | **seed 3, `planner-carry.png`**; seed 8 `9eb3b2d7-c8ef-491a-a67d-eed854324842` |
| The couple arm in arm (`edit_image_pro_flash`, 6) | `ce70b550-d856-4b5f-b5e4-67f89510704f` | **seed 3, `couple-b.png`**; seed 8 `a776a073-f819-46db-adc3-0b7ee6cd69e8` |
| Her walk with the tray (PixMiniMax, 8 frames, seed 5, 1) | `a23ad12c-bc07-4dbe-b5cd-590bec38457e` | `tries/carrywalk5` |
| She holds out her hands (8, seed 5, 1) | `abe9553d-9fa1-4eef-9c6c-2eff1d50b211` | `tries/take5`: the far hand came loose in frames 4 to 7, taken out by the build |
| The couple's cheer, then arm in arm (24, seed 5, 2) | `87f72e57-f598-4dfa-8b37-3744a2529d4c` | `tries/cheer5`: frames 5 to 7 the same picture as 4, left out |
| Their walk (8, seed 5, 1) | `d215e9bd-cb8e-49b4-885a-b52cc6e3c243` | `tries/pairwalk5` |

Built by `tools/build_wedding.py` into `assets/ship/wedding.png` + `.json`, every colour set to the figure's own in the people's sheets. Preview: `docs/part-11-round-3/deck12/wedding-clips.png`, `.gif`. 27 generations.

Added the same day: the planner from behind and facing us with the tray in both hands (`planner-back-rough.png`, `planner-front-rough.png`, `edit_image_pro_flash`, 5 each): **`tries/back3.png`** `69c65765-f9b7-4b4d-aae4-0f4b01302b89`, **`tries/front3.png`** `b7354ea0-8571-4363-823f-4d72f48fcf12`; `back8` `1850a24b-518f-4a0c-b7e6-d49efb20f2bb` not used. `back3` was turned down in play (the user: "Don't you see that her arms/hands are too low": its elbows were at her waist); used instead: `tries/back-own.png`, her own back picture with both arms bent forward, made by `back_arms.py`, no generation.
