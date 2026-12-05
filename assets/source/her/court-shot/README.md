# Her shot at the court's hoop (the court's secret, deck 12; the user, 2026-12-05)

She picks up the ball lying at her toes and makes a two-handed set shot. Built into her sheet as `court-shot`
(`tools/build_sprites.py`, 17 frames, 10 a second), played by the court's secret (`court()` in `src/world/topdeck.js`,
`COURT_SHOT` in `src/config.js`).

1. `snap-with.png`, `snap-without.png`: the running game's own picture of the spot (the renderer's snapshot at game px):
   her standing 14 px aft of the court's ball facing the hoop, the court's players and their balls hidden; and the
   same with her and the ball hidden. `make_start.py` cuts both to 128 x 128 (`set.png`, `start.png`) and makes a green
   copy of the place with her and the ball on it in their own colours (`start-green.png`), and the same without the
   ball (`end-green.png`, the pinned end: her standing frame).
2. The clip: `animate_image_pixminimax` from `start-green.png` to `end-green.png`, 16 frames, 2 generations each:
   - `raw/s7`: job `d8d8a536-dd64-41dd-b63b-f3c37d0def6e`, seed 7: **used**.
   - `raw/s3`: job `01028f93-574b-47a4-a223-029448d33d5b`, seed 3 (red specks all over its ground).
   The prompt: "She bends her knees and leans down, picks up the basketball lying at her toes with both hands,
   straightens up holding it in both hands at her chest, then dips her knees and pushes it up with both hands in a
   two-handed set shot, up and forward toward the top right corner; the ball flies out of the picture at the top right.
   Her arms follow through raised high, then she lowers them and stands still. Her feet stay planted. Seen from the
   side the whole time. The background stays still."
3. `cut.py s7`: her (and the ball while it lies at her toes or is in her hands) out of the green by colour; the ball in
   the air, apart from her, left out. `mend.py`: green pixels kept inside her outline take her nearest colour; the last
   frame is her sheet's standing frame; `clip/` as on the court, `east/` her sheet's sources (her 84 px cell at the
   canvas's (8, 33), where her standing frame matches the start picture pixel for pixel).

The ball is hers from frame 0 to frame 10; from frame 11 the game's ball flies from where frame 10 held it (13 px in
front of her middle, 46 px over her feet). Her heads: six frames estimated (0.6 generations), the rest upright.
