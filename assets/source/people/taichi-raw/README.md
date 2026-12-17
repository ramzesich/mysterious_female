# Deck 12's tai chi class (12AB, 12AC, 12AD; the user, 2026-12-17)

A teacher and two pupils on the sun deck. In the game: `src/world/taichi.js`, `TAICHI` in the config, `haz_taichi_12`; the people `taichi_teacher` (12AB), `taichi_man` (12AC),
`taichi_woman` (12AD), in their own colours. 45 generations and 16 cents of credits.

| Picture | PixelLab job | How |
|---|---|---|
| `tries/12AB-*.png` | character `4029c566-8781-422d-8ebe-b57f0d3efebf` | pro, 64 px, side, the women's style (`4677d8f1`) |
| `tries/12AC-*.png` | character `d5214258-fcc1-496c-9a14-443168e72359` | pro, the men's style (`3ed991ae`) |
| `tries/12AD-*.png` | character `8ab23a8f-5f0f-4125-b5ea-093a5e517b1e` | pro, the women's style |
| `pose-12AB/AC/AD` | `fde73473`, `179f20da`, `6b5c0e36` (`tries/pose-*`) | edits of the east views (88 x 80): the pose in her lane |
| `rail-12AB/AC/AD` | `1a3ea638`, `bc1e140b`, `87608e15` (`tries/rail-*`) | edits of the north views: the arms out; the flowers on his back, the band in her hair |
| the clips | in `clips.py`'s `JOBS` | PixMiniMax on green, pinned: `arms` (rail to rail), `hold`, `wobble`, `step` (seed 5), `slow` (seed 7: the step in slow motion) |

- The poses and every frame are set back on each one's approved colours (`colours.py pose`, `colours.py rail`, `clips.py`).
- **The step is the slow take:** asked for "in very slow motion, evenly over the whole clip ... reaches the final pose only at the very end", all three arrive together; with the first wording one was there in 5
  frames, another in 8. The teacher's last three frames are the quick take's: in the slow one her jacket's buttons show and then go.
- After a change: `clips.py` (`--fetch` downloads), `to_sheet.py`, then `tools/build_people.py`, `tools/build_heads.py`.
