# Deck 11's towel war (the user's VS, 2026-12-13), approved

Two ladies tug one of the ship's deck towels over the one lounger between the chess set and the first pool; in the place of the
two sunbathers there ("they do not fit our usual NPC's"). In the game: `src/world/towelwar.js`, `TOWELWAR` in the config,
`TOWELWARS` in `tools/population.py`, the sheet `assets/ship/towelwar.png` (`tools/build_towelwar.py`), in their own colours.
The choices and the user's words: `docs/part-11-round-3-log.md`, "Deck 11".

| File | What |
|---|---|
| `tries/*-<direction>.png`, `sheet.png` | four pro characters (64 px, side, the cabin maid's style, 10 generations each): the glamorous lady VX, **VY** (the coral turban), the sporty older one **VZ** (white visor, turquoise), WA; ids in `tries/jobs.txt` |
| `rough.py`, `tries/tug1..3.png` | the two in a tug from a rough of their standing pictures (`edit_image_pro_flash`, 6 each): **tug2** |
| `towel_rough.py`, `tries/cloth1..3.png`, `ship1..2.png` | the towel as cloth, gathered in their fists; then the ship's own, mint-green and white stripes along it, white borders (the user's photo of deck 11): **ship2** (11B) |
| `tone.py`, `still-11C..E.png` | the sporty lady's tracksuit in other tones, by hue: **11C**, purple |
| `longer.py`, `still-11F..G.png` | the towel longer, its middle columns said over: **11G**, 82 px from fist to fist |
| `start.png` | the clips' first and last frame: 11G on 156 x 96, soles on row 93 |
| `clips.py`, `raw/` | PixMiniMax, pinned to `start.png`, 1 generation each: **tug2** (16), **fly2** (12; her dash, 11J); tug1 (the towel tilts), fly1 not used |
| `clean.py`, `clean/` | the clips made clean on 180 x 96: in each frame of the tug the still's own towel laid between that frame's fists (found by their skin; the generator smudged its edge), the cap cut by the picture's edge whole again; the towel's two ends a frame, `towel.json` |

92 generations in all. After a change: `clean.py`, then `tools/build_towelwar.py`.
