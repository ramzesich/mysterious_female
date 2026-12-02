# Deck 6's binoculars: the Gdański Klub Morsów (the user's D5, 2026-12-02)

The view through the binoculars on the promenade's sill (101.2 m): the Gdańsk winter swimmers in the club's blue knitted
caps with white pompoms, taking a plunge off a Baltic beach. Built by `tools/build_binoculars.py` into
`assets/ship/binoculars/`; played by `src/world/binoculars.js`. The first look earns her the club's badge (its close-up
`assets/source/closeups/morsow-badge.png`, its HUD icon `badge/hud-icon.png`; the flag `morsow`). Every piece was shown
to the user and approved before it was placed (the record: `docs/part-11-round-3-log.md`, D5).

- `rough_d5*.py`, `D5-rough2.png`: the flat roughs of the shot (the second approved: the shore 16 px lower, the swimmers
  smaller and nearer the sand).
- `shore/`: the rough's shore band (y 100 to 180) in three overlapping 256 x 80 pieces (`rough-a/b/c.png`, x 0, 172,
  344) redrawn by `edit_image_pro_flash`, seed 11: `gen-a.png` (de99d032), `gen-b.png` (1fd34dba), `gen-c.png`
  (5c6fdeb0); then a and c again with b as the reference, `gen-a2.png` (27c2e2f5), `gen-c2.png` (464966ff). The build
  uses a2, b, c2. `shore6.py` is the try the build was taken from; `morsow-bg6.png` the approved picture.
- `swimmers/`: the stills, `create_image_pro_flash` 32 x 40: `try-m3.png` (18cfd79c), `try-m17.png` (0be39844),
  `try-w5.png` (d66f1ce8, the woman whose cap all wear); the men's caps redrawn with her as the reference,
  `try-m3b.png` (9009402c), `try-m17b.png` (e654fc08), her pompom's pixels put on both (`-pom`); **`swimmers-by-hand.png`:
  the user's own Paint touches on the three (sea blue #96CDEE empty): never written by a tool**; the two more, with the
  approved ones as the style, `try-w8.png` (644f69a1, the blonde), `try-m9.png` (6eb83500, the grey-bearded man).
- `swimmers/clips/`: PixMiniMax, 48 x 48 on a flat sea-blue set (`set-*.png`), each pinned to end on its start:
  `wave-woman` (55b9cf00), `dunk-man` (7b8ebedd), `dunk-blonde` (ffc369b9; frames 13 to 15 left out),
  `wave-bearded2` (e6d6a158), `splash-grey2` (9dd15607); not used: `wave-bearded` (f546c985: hardly moved, lost his
  beard mid-loop), `splash-grey` (f9222850: read weakly). `cut.py` is the try the build was taken from.
- `badge/`: from the user's photo of her pin (`reference/photos/collectibles/gdanski_klub_morsow.heic`, git-ignored,
  never sent whole: the pin cut out onto a flat ground, its ring's words painted out; the cap's emblem kept, the user's
  word: that cleaned crop is kept beside the photo, `reference/photos/collectibles/derived/morsow-badge-clean.png`, git-ignored as the photo is); redrawn by `image_to_pixelart` 112 px, `px-default.png` (61d07ce5, **chosen**), faithful
  `px-faithful.png` (dab78100), `image_to_pixelart_pro_flash` `px-proflash.png` (9defaa0c); the lettering set back by
  hand by `letter3.py` (Segoe UI Bold, each letter turned to its place; the acutes by rule): `badge-closeup.png`.
  The HUD icon: `conv.png` (2e2c6b89), `gen2.png` (076447da, the look chosen), `gen5.png` (b1e6501e), then at the
  socks' height in gen2's colours `s2.png` (89c5aafb), `s8.png` (b841cc0e, **chosen**: `hud-icon.png`), `s13.png`
  (6a930c62).
