# Deck 10's guest of 10230 (row 65, `guest10230`)

The Refinement session's deck 10, the user, 2026-12-12 (`docs/part-11-round-3-log.md`, deck 10's section): the guest of cabin
10230 paces his stretch of the corridor in the ship's white dressing gown, looking at his watch, waiting for his tea (10L
"Waiting, and he takes it", then "At his door"; 10M "Dressing gown + slippers"; 10N "A look back"; 10O "Eats it"). Once the
tea is hers he is waiting at his open door ("Already waiting"), and takes it from her hands there. Every picture and clip
approved one by one. 39 generations (his take facing left the last 6; the tea's tray, 15 more: `../../things/tray-tea/`).

**His watch is on his left wrist**: it shows facing left and is hidden facing right, so his side clips are made for each way
(`-l`), never mirrored; his bite is the one clip mirrored (the eaters' way).

| Picture | Job | How |
|---|---|---|
| `tries/a-*` | character `58ee353e-24ae-42b3-b95e-8fabc98d4654` | `create_character` pro, the men's style `3ed991ae`, 64 px, side; **approved** (61 px, head 17) |
| `tries/walk-r`, `tries/walk-l` | group `bb6c32b4-6854-4e27-94be-1ff55986f2da` | `animate_character` skeleton-v3, `walking-8-frames`, east and west (96 px canvas, cut to 64 by `setup.py`); his planted foot ~2.7 px a frame |
| `tries/watch-r` | group `60d7da5e-4112-4832-9add-08191a6ba8d6` | PixMiniMax from east pinned to it, 16 frames: **not used** (his hand at his chest, no watch: "a hand on the heart") |
| `tries/watch-r2` | group `f36e52cb-6ce5-471e-81e0-2b463d0d71cb` | the same, "raises his forearm straight out ..., bows his head to look down at his wristwatch": **used** |
| `tries/watch-l` | group `8bc32a1e-abdb-4576-847e-839d6ac954c9` | the same from west; mended into `tries/watch-l-fix` by `tries/mend_tap.py`: frames 9 to 12 a stray hook over his wrist (the other hand's tap drawn without its hand) laid back from frame 8; frame 4 (the user: "Fix the watch here") its forearm frame 5's a row lower (the watch a dash floating over the wrist, a stub of sleeve under it) |
| `tries/back-r`, `tries/back-l` | groups `1bef6e14-7c4e-456f-97a6-478f62f7697d`, `21f738bd-4434-4f54-858e-57a384277228` | PixMiniMax from east / west pinned to it, 12 frames: his look back over his shoulder (her dash past his front); west mended into `tries/back-l-fix` by `tries/mend_back.py` (frame 10's far hand black, frame 11 a black block by his hand) |
| `tries/hold/pose-1.png` | image `3804c3dc-db24-4d90-89d3-a992bcfc686b` | `edit_image_pro_flash` of east (seed 1, his own colours): his near hand held out at waist height, palm up, empty (people-rules B) |
| `tries/hold/clip-1` | `9dfa730e-820a-41c0-abd1-de56e10fa0bc` | PixMiniMax from the pose pinned to it, 8 frames: his bite (0 the pose, 3 at his mouth, 5 starting down); his hand traced frame by frame, frame 4's set by hand at his mouth (the trace fell on his eye): `FISTS.guest10230` in `src/world/people.js` |
| `tries/take/load.png` | | the game's own tray (`tray-22`, as `src/world/carry.js` draws it) and teapot (`delivery-teapot`), stood as her carry stands them |
| `tries/take/start.png`, `rough-end.png` | | east with the load where her hands hold it, 30 px aft of his door (start); at his chest (the rough end) |
| `tries/take/end-1.png` | image `bc0704c1-5c42-42b3-8e32-e991fc07a6b7` | `edit_image_pro_flash` of the rough end (seed 1): both hands under the tray's ends |
| `tries/take/clip-1` | `8ee685f9-aae1-45ea-8083-a0132da34ce3` | PixMiniMax from `start.png` to `end-1.png`, 8 frames: he reaches, grips, draws it in; into `tries/take/clip-1-load` by `tries/take/lay_load.py`: the generator's tray and pot cleared and the game's laid back where the clip has them (the lid's knob per frame), turned as in her hands (her spout toward him); frames 0 to 3 on the very px of hers (see below) |
| `tries/take/start-l.png`, `rough-end-l.png` | | west with the load where her hands hold it from his forward side (the user: "make her pass the tea from the right" or the left), and at his chest |
| `tries/take/end-l-1.png` | image `45ca02c0-da24-4fdc-9f36-e32803a23572` | `edit_image_pro_flash` of the rough end (seed 1): both hands under the tray's ends, his watch kept |
| `tries/take/clip-l-1` | `0d2d530e-97b6-4f84-a388-9b6dacef85a2` | PixMiniMax from `start-l.png` to `end-l-1.png`, 8 frames; into `tries/take/clip-l-1-load` by `tries/take/lay_load_l.py`: the tray kept where her hands hold it until his grip (frame 4; the generator moved it from frame 2), the clip's copy cleared to the tray's last row (a row more took his hands' outline) |

**Since the tray was generated** (2026-12-12, A), `tries/take/load.png` is the new tray (28 x 5) with the pot on its rim, and
both `lay_load*.py` lay it in (centred where the bar was, the clip's copy cleared in the old bar's box). Frames 0 to 3 have it
1 px higher than the clip, measured in the running game against her hands' tray, both sides: the same px.

`setup.py` writes his folder `../guest10230/` (stand, back, front, `stand-l`, `walk`, `walk-l`, `watch`, `watch-l`, `glance`,
`glance-l`, `bite`, `take`, `take-l`); then `python tools/build_people.py` and `python tools/build_heads.py`.
