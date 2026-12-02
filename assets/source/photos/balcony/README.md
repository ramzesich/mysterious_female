# Deck 8's first balcony: the painting on its easel (`slot_balcony`)

The user, 2026-12-02: "a picture hung on the window is weird. Let's replace it with a painting on an easel, standing on
that balcony. It stands on the balcony's floor, behind the balcony's side on the z-axis. It is seen in profile. When we're
there, a press on E activates it in a regular picture-viewing way."

## The easel (`easel/`)

The game's own auction easel (`easel-painting` in the ship atlas, a front view, 36 x 61) on a 64 x 64 canvas
(`src-front-64.png`), redrawn in strict profile by `edit_image_pro_flash` (5 generations each):

| Try | Seed | Job id |
|---|---|---|
| `e1.png` | 7 | d417a2de-1a69-4ac9-b61b-d16f54069c6a |
| `e2.png` | 21 | 98f3cced-1b5a-41c0-a34c-ce813eff67ea |
| `e3.png` | 3 | **Used** (the user's "3"): 69feb0e2-b75b-4793-81c7-e9a21840b159 |

Try 3 cropped to its pixels and mirrored (the painting's face aft, toward where she comes from) is
`assets/ship/photos/easel-profile.png`, 19 x 61, in its own colours. It stands at 74.17 m ("where she stands in your
screenshots"), on the balcony's floor, under her depth and so behind the glass front (`art` in `SLOTS`,
`tools/population.py`; `src/world/world.js`'s `slot`).

## The painting

Three photos of the user's (`reference/photos/painting_1.heic` to `_3.heic`, git-ignored, never committed), each sent at
full detail (2048 x 1536 or 1536 x 2048):

- **1, the sturgeon: used** (the user's "1a"). "The sturgeon one has to be cut from the photo"; "Crop the fish. The
  sturgeon should be painted swimming in the sea. Also its tail has to be completed." The fish cropped from the museum
  photo and cut out by GrabCut, the sign panel behind its tail taken off along its back's line (`sturgeon-cut.png`), set 172
  px long on a 224 x 168 sea gradient with room for its tail (`sturgeon-sea-in.png`), then `edit_image_pro_flash` (9
  generations each): "A pixel-art painting of this same Atlantic sturgeon swimming in the open sea ... Complete its tail
  on the right: a sturgeon's shark-like tail, a long pointed upper lobe and a short lower lobe."
  - `sturgeon-a.png`, seed 7, job 3bf06a81-7289-4d7d-bfd9-a825998760bf: **used**, as `assets/ship/photos/slot_balcony.png`
    (shown in its gold frame at 2x by `library.panel`).
  - `sturgeon-b.png`, seed 21, job ad1f7ac4-f8f1-4cb3-9ec7-a4ee37799915: the deeper sea.
- **2, the rail** ("ФСБ ПАСУТ СУКИ!"): `rail-try1.png`, `image_to_pixelart` 168 x 224, redrawn, seed 7, job
  b95b0a4b-d557-4735-8205-c55ac6fb1f1a. Kept (the user: "Keep the rest, maybe I'll use them later"); its У and ! a little
  off: set the words in by hand if used.
- **3, Raganų kalnas**: `raganu-try1.png`, the same, job 0487ca3e-96f5-4a15-ad19-0d6dd01717ab. Kept; the carving's lower
  left reads "RA" where the photo has "KA": mend it if used.

35 generations in all.
