# The wrong colour: the salon's stylist and his client (deck 11, 57 m), 2026-12-15

He dyes her hair green, blue, pink and at last her own red; she never looks up from her phone, then shakes her head (the user: "1" of five ideas; **11DR**, `gen/pair-2.png`).
Built by `tools/build_salon.py` into `assets/ship/salon/colour.png`, `colour-phone.png`, `colour.json`; played by `src/world/wrongcolour.js`.

| File | What |
|---|---|
| `pair.py` | The rough: the client turned round (`assets/source/ship/salon-client-2`) and the stylist from his own sheet, 128 x 96 on green (`pair.png`) |
| `still.py` | The tries mended: his own head back (they drew his round glasses as black shades) |
| `bottle.py` | 11DR's bottle drawn over by rule; `still/start.png`, every clip's first frame |
| `starts/` | The later clips' first frames: rubbing (`pour-3`'s 29), she alone (`lady.png`, 72 x 72) |
| `fetch.py` | Every clip's job and the download |
| `scene.py` | The round on one clock; her hair, the foam and the bottle turned into each colour by rule; her phone's feed drawn by rule, up with her finger |

| What | Job |
|---|---|
| `gen/pair-1.png` (11DQ), `pair-2.png` (**11DR**), `pair-3.png`: `edit_image_pro_flash` of `pair.png`, seeds 1 to 3, 6 generations each | 7e7f3061-558a-4f3d-9418-7a1937a75e39, d24898a9-ddba-4360-b48a-3fe28f0ba894, 3e49f4a1-09a3-43d9-aa7d-e2ee9260476a |
| `scroll-1`, `pour-3`, `gape-2`, `proud-2`, `no-1` (used); `mirror-1`, `pour-1`, `-2`, `gape-1`, `proud-1`, `no-2` not used: PixMiniMax, 37 generations in all | in `fetch.py` |

The film and the roughs over the game: `docs/part-11-round-3/deck11/st_*.py`.
