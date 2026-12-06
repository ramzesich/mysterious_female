# The crew's hammock (part 11, row H; the user, 2026-12-06)

At the boat walkway's forward end (100 to 103.8 m, made free by moving the first two boats 3 m aft). Built by
`tools/build_hammock.py` into `assets/ship/hammock/`; played by `src/world/hammock.js` and `Library.read()`.

| What | Choice | PixelLab job |
|---|---|---|
| `tries/cy-striped.png` | CY, striped navy and white canvas, wooden rods (chosen) | map object `70f8a380-e679-482d-a144-5781b9429f92` |
| `tries/cz-rope.png` | CZ, rope net (not chosen) | map object `3d6b25ca-75c2-4c34-a3be-bb43484777d2` |
| `tries/da-olive.png` | DA, olive canvas (not chosen) | map object `1a41502b-4f81-4922-9af4-068b3b2238a4` |
| `cy.png` | CY cleaned: the two hooks it hung under its ends taken out (`clean.py`) | |
| `de/rough.png` | Her own reading frame from the cabin bed (`assets/source/her/reading/bed/16.png`, turned) set in the hammock in the game's picture of the place (`docs/part-11-round-3/deck7/h_de_rough.py`) | |
| `de/try-d7bddcbc-...png` | DF, she lying back, the book on her knees (not chosen) | edit_image_pro_flash `d7bddcbc-424b-419f-98da-05be208029eb` |
| `de/dg.png` | DG, half sitting, knees up, the book held up (chosen): the try as it came | edit_image_pro_flash `f867dafc-7bf1-40e9-b159-bc623341b5fb` |
| `de/dg-by-hand.png` | **The user's own Paint touches of DG (20 px round her face, the book, her knees): never written by a tool** | |
| `clips/` | `start.py` the green set, her standing frame (`stand.png`; `stand-gen.png` the one the clips were made from, 2 px lower) and DG on green (`end.png`); `raw/in-a/` getting in (stand to DG, 16 frames) | PixMiniMax `4bf31351-f094-4a9e-ac21-d348011d8b29` |
| | `raw/out-a/` getting out (DG to stand, 16 frames) | PixMiniMax `6b9f9b66-d72f-4c69-a9e2-c84043b9833c` |
| | `raw/sway-a/` a reading sway (not used: the user, "We don't need the reading animation, no other place have it") | PixMiniMax `758f5a8b-c14d-4eb7-87f3-e5f963f6bb25` |
| `clips/cut/` | `cut.py`: cut out of the green, less what the game draws (the railing, the strap, the outer wall), loose specks out, her shoes' maroon to her own colour, the held end frames left out, the pinned ends the pictures themselves | |

18 generations in all.
