# The gym ball's gag (deck 11, 51; the user, 2026-12-19, 12BT)

"Make her balance on the ball funnily, then lose her balance and fall on her back, legs up, while the ball is rolling forward from underneath her. No need for a bubble." Whichever way a gym ball meets her (`Roller.ride` in `src/world/movers.js`, `GAGS.gymball` in the config).

She is made on a flat magenta disc of the ball's size, on green, so that only she is the generator's; the game draws its own ball under her. `sets.py` the pictures sent, `keys.py` the four key pictures on one clean green, `fetch.py`, `grid.py`, `cut.py` -> `clip/00` to `32`
(her soles on the disc's top, row 81; lying, her back on the floor's row 105, measured by the lowest row as wide as she is: by the tips of her hair she hovered 3 px, the user's correction), `preview.py` -> `docs/part-11-round-3/deck12/ball-gag.gif`, whose clock the game's is. After a change: `cut.py`,
`tools/build_sprites.py`, `tools/build_balconies.py`, `tools/build_heads.py`.

| In `tries/` | Used | Job |
|---|---|---|
| `plane-s3.png`, `topple-s3.png`, `back-s3.png` (`edit_image_pro_flash` of her stand) | the key poses | 4b41909a-1922-4dfc-8e11-190adb8ebdcd, 291e6ce8-9926-40ac-bdf6-bb810de0837d, 5a357127-c46d-429e-8399-9c43a2bd2d19 |
| `back-s11.png` | no | 3f906810-6ae1-44a4-95db-60449e821799 |
| `tip/`, `swing/`, `fall/`, `lie/` (PixMiniMax, pinned both ends) | all | 8d82bebf-213c-4bfd-a4f5-b42b947fc6a6, 1217d580-659d-4e11-a02d-d6cd2db66f00, b432ae85-0ba3-45be-aa22-79835f13922f, b6655735-01ad-45ec-ad6c-08da341dc78c |
| `wob-s3/`, `wob-s11/` (from her stand by words alone) | no: too tame | 6d15920e-a44f-4a81-8683-6d237e1eebc8, 992bdcfa-67ba-410f-bb07-9e0a77e60813 |

0.14 dollars in all.
