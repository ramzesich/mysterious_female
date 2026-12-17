# The wedding cake's fall (the user, 2026-12-17: "make the cake spill look more real")

`sets.py`: the clip's first picture (`start.png`: the cake leant over on its tray, 31 px over the floor, as she carries it) and a rough of the last (`rough.png`, the cake's own tiers laid on the floor), 96 x 80 on flat blue.
The mess (`edit_image_pro_flash` of the rough, 5 generations each): **`end.png`, seed 3** `281bdea8-dffc-4852-9f97-1e169eb12424`; seed 8 `dedbf00a-df65-4484-b566-23065ed20cdc`.
The clip (PixMiniMax from `start.png` pinned to `end.png`, 1 generation each): **`tries/fall9`**, 16 frames, seed 9 `647b087d-a3b1-4819-bc06-4e87a297212f`; `fall5`, 12 frames, seed 5 `c1d8147c-fe4a-44d7-b601-3d6cf3eea34c`.
Built by `tools/build_cake_fall.py` into `assets/ship/cake-fall.png`; played by `Carry.topple` (`FALL` in `src/world/carry.js`).
