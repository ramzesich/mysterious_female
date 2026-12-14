# Deck 12's old lady, made again from scratch (the user, 2026-12-14), approved

"Same lady, but generated from scratch, in a proper reading position, fitting her lounger. The lounger also has to be a standard ship lounger, like
in other places", "with all the required animations". In the game: `src/world/oldlady.js`, `OLDLADY` in the config, her sheet
`assets/ship/oldlady/lady.png` (`tools/build_oldlady.py`), in her own colours. The story of it: `docs/part-11-round-3-log.md`, "1b, the cocktail".

| File | What |
|---|---|
| `fetch_tries.py`, `tries/*-<direction>.png`, `sheet.png` | three pro characters (64 px, side, the cabin maid's style, 10 generations each): 11R, **11S**, 11T; ids in `tries/jobs.txt` |
| `rough.py`, `tries/read1..3.png` | her reading on the lounger, from a rough of her own standing picture turned limb by limb (`edit_image_pro_flash`, 5 each): 11U, 11V, **11W** (read3) |
| `still.py`, `poses.py`, `stills/` | her stills by rule (her skin at her standing tone, the lounger's specks off, her outline closed): reading, the mojito in her hand, the book held out, asleep; the mojito and the shut book, drawn at the game's size in the wish's colours |
| `sets.py`, `sets2.py`, `sets/` | the clips' first and last pictures: the stills on one colour (blue where the green mojito is), the lounger a darker flat shape of it |
| `clips.py`, `raw/` | PixMiniMax, 1 generation each; which are used: `tries/jobs.txt`; her hurried steps her character's `running-8-frames`, skeleton-v3, stride 0.6 |
| `out.py`, `clean.py`, `clean/` | cut out of their sets (the ground's colour drifts from frame to frame: taken from the picture's edge inwards), every colour brought to one of her stills', frames left out that failed, barefoot by rule as she lies |
| `cover8.py` | her book's blues to its real cover (black, the teal band), laid on at the build (the user, 2026-12-14: "The cover should match the real cover") |
| `place.py` | a still tried at her spot (offline; `docs/part-11-round-3/deck11/ck_place.py` does it in the running game) |

82 generations, and 20 for four edits of the old figure, dropped. After a change: `clean.py`, then `tools/build_oldlady.py`.
