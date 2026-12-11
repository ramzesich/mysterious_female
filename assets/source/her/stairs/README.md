# Her climb on the atrium's staircase (the user's stairs overhaul, 2026-12-11; approved the same day)

Four clips of her own character ("Bumbusik (final)", `ebd5dadc-1318-4717-b0c0-6f429a7a58f0`), custom skeleton-v3: the
motion written as poses (`poses.json`: `up`, `down`), 3 generations a direction, her look and size kept (59 to 60 px in
every frame). Frames 96 x 96, her floor at row 79, her middle at column 49 (up-east), 47 (up-north, down-east), 48
(down-south). In her sheet as `stairs-up`, `stairs-up-away`, `stairs-down`, `stairs-down-to` (floor rows 77, 77, 78, 77).

| Folder | What | PixelLab animation (group) |
|---|---|---|
| `up-east/` | Up the sweep, side on | `stairs-up-b`, "walks with high knees" (c0d67fdc-d026-43bf-8f4a-8493426e12ac) |
| `up-north/` | Up the base steps and the upper half, her back to us | `stairs-up`, north (ffa832b1-1c67-47b1-b792-93c758623dec) |
| `down-east/` | Down the sweep, side on (flipped in the game: she faces down the arm) | `stairs-down`, east (23732fe9-db3b-44c9-91fa-868135572391) |
| `down-south/` | Down the upper half and the base steps, facing us | `stairs-down`, south (the same group) |
| `tries/up-east-with-lines/` | The first side-on climb: the generator drew stair lines under her feet, since the action named stairs ("walks up stairs"). Never name the stairs | `stairs-up`, east |

## The motion and how the game must place it

A step is 0.10 of her box along and 0.082 up (about 10 px and 8 px: the staircase's treads). Eight frames are two
steps. In her own frame her pelvis stays and her feet move: going up, the standing foot goes from half a step ahead
and one rise up, back and down to her floor, while the other swings up past it; going down, the reverse. So **her
origin (her floor row) rides the line through the treads' nosings**, and a foot lands on each tread as she passes a
whole step: frame 1 at an even step, 4 frames a step (`assets/source/atrium-stairs/preview/anim.py` plays it so, 5 steps
a second, the view changed from side to back at step 8 of an arm's 16; `preview/climb-in-place.gif`).

## With a load in her hands (approved 2026-12-12)

The same four with her forearms level at her waist, empty: the game puts the tray and its load at her fists (`STAIR_HOLDS`
in `src/world/carry.js`: 10 px ahead and 33 up going up, 12 and 32 coming down; her back or her front to us, at her
middle). The same poses with both hands set at [+-0.09, 0.09, 0.072] and the elbows down (`poses-carry.json`).

| Folder | PixelLab animation (group) |
|---|---|
| `up-east-carry/`, `up-north-carry/` | `stairs-up-carry-b` (7bb17f34-6c22-4197-a591-d8bd42c119bb) |
| `down-east-carry/`, `down-south-carry/` | `stairs-down-carry-b` (e6a55612-9384-44b6-bea6-3763175af942) |
| `tries/carry-arms-out/` | The first pair (03baf916-..., 79ca1ad8-...): hands set 0.14 ahead, past her reach, so her arms came stretched out |

In her sheet: `carry-stairs-up`, `carry-stairs-up-away`, `carry-stairs-down`, `carry-stairs-down-to` (floor rows 78, 77,
77, 77; the same middles as the four above).

**No clips with Bumbot in her arms:** holding him she is walled into the forward lobbies of decks 7 and 8 and never
reaches the atrium.
