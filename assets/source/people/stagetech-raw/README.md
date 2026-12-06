# The Stardust balcony's stage tech on his ladder (row 93, 2026-12-06)

The plan's row 93, made over by the user: "clear the two seats, one on each side of the line" (AK: the old man and the
boy out of their seats at 226.05 and 227.95 m, three empty seats), then "an electrician on a ladder, fixing a lamp above?
Sparks flying down, and an electricity discharge from above shocks us ... narrower ... clear of the sitting neighbors".
The ladder in front of the three seats (AS), he and the ladder centred as one on the middle seat, the lamp flush on the
ceiling above him to his right, over the seat; the discharge AT made over (two thin orange-and-white bolts,
`docs/part-11-round-3/deck7/r93_discharge.py`); his look the theatre's stage tech (AX), of two tries "B"; her gag deck
4's shock (29, BA). PixelLab, balance before 5,468.

| What | Tool | Id / job | Cost | Used |
|---|---|---|---|---|
| try A (lean, dark hair, stubble) | `create_character` pro, 64, side, style `3ed991ae-…` (the drill's officer) | `a03b566e-c48f-4957-8a0c-7dc3f1dc4ba8` | 10 | no |
| try B (stocky, shaved head, beard) | the same | `9d11f240-0c81-4b70-a1f6-2cd8ea431fc5` | 10 | **yes**: `tries/B/` |
| on the ladder, try 1 | `edit_image_pro_flash` of `ladder/rough.png` (B's north-east on a ladder by rule, the lamp, green), seed 1 | `ac1be335-c917-408f-b35c-e31e162745c4` | 6 | no (his cable coil lost) |
| on the ladder, try 2 | the same, seed 2 | `c36ba856-0c23-4384-9269-820fc4d4d727` | 6 | **yes**: him and the lamp, `ladder/compose.py` |
| ladder 1 | `create_image_pro_flash` 40 x 60, seed 1 | `386b0d9e-7b0f-4e12-95a8-a42221f967c5` | 5 | **yes** |
| ladder 2 | the same, seed 2 | `a258c406-31b3-4d79-a4c1-e99d6dc4eace` | 5 | no (half turned) |
| ladder 3 | `create_image_pro_flash` 48 x 84 (taller: "ladder has to be higher. He has to stand on the side of it"), ladder 1 the style, seed 1 | `15dcc08c-c46f-4c10-b08d-dcc7150c79f4` | 5 | its height approved; not used ("generated from a bit of a side angle, so that the stairs would be seen") |
| ladder 4 | the same, seed 2 | `5fea59c8-e32d-4498-991a-3d299bbd1afd` | 5 | no |
| ladder 5 | `edit_image_pro_flash` of ladder 3, "seen from a slight angle from the front-left", seed 1 | `3314245e-70bf-46fb-833e-5f3f53a56e6c` | 5 | **yes**: its treads between two front rails |
| ladder 6 | the same, seed 2 | `d9479860-d530-4355-992d-dc66aa6507ff` | 5 | no (rungs, thin) |
| ladder 7 | `create_image_pro_flash` 48 x 84 in ladder 3's style, seed 3 | `21398031-72ba-41a1-bef7-80f983381c8d` | (failed: "heavy load") | no |

`ladder/compose.py`: try 2 cut from its green (its fringe too) onto ladder 5, his soles a row into the top surface of its
tread 59 px over the floor, he and the lamp 3 px lower together, the lamp's plate 3 rows deeper (still flush); `still.png`, `man.png`, `lamp.png`,
`ladder.png` in one frame of 88 x 136 (row 135 the floor's, rows 0..7 the ceiling's).
