# Deck 8's older gent filming the atrium (`filmer`)

The user, 2026-12-10, in the place of row 72's carpet fitter ("I don't want two carpet fitters in the game"): KO (a guest
filming at the railing), KZ (facing us, filming down over it), LC (a tangerine: he films it), LE (her dash: he films her
going), LI (an older gent), B (his tablet held upright). 27 generations.

| Picture | Job | How | Used |
|---|---|---|---|
| `south.png`, `east.png` | character `21298837-00e8-40ba-971f-ea81f68cac1f` | `create_character` pro, the men's style (`3ed991ae`), 64 px, side | his front |
| `tablet-a.png` | `0c8c2feb-f277-48ba-be57-b332a6db493c` | `edit_image_pro_flash` of `south.png`: the tablet held out, its back to us, seed 31 | no |
| `tablet-b.png` = `tablet.png` | `928e6981-3e30-4899-99a6-796aba52b445` | the same, seed 32 | yes (B) |
| `clips/film` | `96487d6c-21f6-474d-858f-4238e2b26f6a` | PixMiniMax, `tablet` to `tablet`, 8 frames, seed 51 | frames 0 to 7 |
| `clips/step-r` | `ac62d806-412e-4280-ae21-796f6500c7a3` | `tablet` to `tablet-r12` (12 px right), seed 52 | frames 1 to 8 |
| `clips/step-l` | `6780f537-1872-43e6-93ba-c25918c472ea` | `tablet` to `tablet-l12`, seed 53 | frames 1 to 8 |
| `clips/look-r` | `14f94aa5-215c-4cc5-b272-20cb81968751` | `tablet` to `tablet`, turned to the picture's right, 12 frames, seed 54 | frames 1 to 12 |
| `clips/look-l` | `1b9e52ad-5edd-4780-8b62-5d2dda5d1363` | the same to its left, seed 55 | frames 1 to 12 |

`../polisher-raw/setup.py` lays them into `../filmer/`. In his own colours (`tools/cast.py`); facing us, never mirrored.
His mover: `src/world/filmer.js` (a tangerine filmed where it is going: the way it rolls, else the side it lies on).
