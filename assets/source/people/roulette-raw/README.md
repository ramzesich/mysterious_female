# The roulette's croupier and old lady, one round on one clock (deck 7, 158 m; the user, 2026-12-19)

Place 5 of the still people (`docs/plan-the-rest.md` §7n). Both made again (the lady was shrunk and sat on a stool of her own, the croupier's arms were behind the table) and the table, the chairs and the walls with
them (`assets/source/casino/README.md`). In the game one person, `../roulette_pair/` (`amb_croupier`), since the two must be in step: the bet of two blue chips laid, the wheel spun, the old lady leans in, the wheel
slows and is stopped, she slumps as the chips go back, sighs, sits up; 12.2 s. Neither her cry nor a tangerine reaches them. The old folders (`../croupier/`, `../roulettelady/`) are kept.

| File in `tries/` | Used | Job |
|---|---|---|
| `pair-s3.png` (`edit_image_pro_flash`, `method="reference"`, the style `../cagneys-raw/pair.png`) | the two, at the old table | 3e7d8e3e-d999-4db0-9784-2c9b50c8b59a |
| `pair-s11.png` | no | 4a3e4c46-bb49-4359-8a96-736a14480c94 |
| `fit-s11.png` (text; the two at the new table, the croupier's hands drawn again) | the croupier, her hand on the rail | ca294452-48b2-48e0-b670-dc3a5b789cc9 |
| `fit-s3.png` | her arm and hand at the wheel | 8f8ad1e2-45ea-4ec7-bd7a-65e9d9fcc030 |
| `spin-s21/` (PixMiniMax, 16 frames, back to its start, the furniture one flat green, as the next three) | the spin, her hand drawn back | 71362c17-d719-4d90-91d0-c2bb85694a30 |
| `slide-s21/` | her reach to the chips (4 to 9 stretch her arm: not used) | 720c7eee-3db4-40ee-8c46-6815a952bc1b |
| `lean-s21/`, `slump-s21/` | the old lady's hope and her loss | 39430156-4d95-444e-863e-ad7746f8eaf1, 0cc2d8ee-1fbb-40de-bd6f-bc0bfa1ba489 |

- `seats.py` (the first rough), `cut.py` (the first painting cut), `fit.py` (at the new table), `two.py` (the two as they are, the clips' first frames).
- `clips.py`: the round (`run()`), each picture made of the croupier's frame, the lady's, the bet, the wheel's turn and the ball. **The wheel's handle, pockets and ball are drawn by rule** (`turret`), the chips are the
  blue stack's own. After a change: `clips.py`, `tools/build_people.py`, `tools/build_heads.py`, `tools/build_ship_map.py`; its numbers a second are in `tools/cast.py` too.
- `gif.py`, `strip.py`, `place.py`: previews; `fetch.py` a clip's raw frames.
