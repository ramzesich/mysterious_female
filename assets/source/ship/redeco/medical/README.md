# The Medical Center's room, deck 3 (docs/plan-the-rest.md §7j, step 1; 2026-12-07, APPROVED)

384 x 144, its door 227 px in (80.8 to 88.8 m: the plan had it 59 px in, over the first 3.5 m of her crew cabin; the user:
"It doesn't overlap her own crew cabin, right? ... Maybe the door should be more centered, and the view shifted left").
**Used: `D.png`** (tools/draw_rooms.py's `medical` adds the door and clears the porthole's glass).

1. `flat.py`: the room drawn flat, every group of pieces at its place (`PLACE`), four looks (`LOOKS`).
2. Looks A (deck 3's own), B (an old sick bay), C (a modern clinic), in the plan's layout: `tries/first-layout/`, `look.py`
   (the halves joined). The user: "Can you generate another look? Modern cruise ship medical bay. Not a clinic": D.
3. D in the new layout: three redraws, glossy (seed 5), too flat (6, E; 13, F). `compose.py`: D's pieces from the first
   layout's redraw, each by its shape, moved to its place on E's plain walls: `D-composed.png`.
4. "Fix the stethoscope": `steth/` (`base.py` takes the old one out, three inpaints, `draw.py` builds it px by px after the
   first; then the last specks cleaned and the porthole 14 px lower, at the game's horizon): `D.png`.

`edit_image_pro_flash`, 208 x 144, "Keep every shape in this picture exactly where it is ...", 6 each (p1 x 0..208, p2 from 176):

| What | Jobs (p1, p2) |
|---|---|
| A, B, C, first (seeds 5, 13, 27) | `9e7b0c80`, `a3539035`; `1d560a51`, `7ef1ca7d`; `2dc57815`, `2f60be08` |
| B, C again, drawn into the rough (seed 5) | `bad6bbbf`, `cb322a7d`; `3f9a3fca`, `82df91e1` |
| D, the first layout (seed 5): its pieces used | `c4a65601-2e4f-4782-bad4-ac3295025e34`, `fccdc064-7f99-45a4-8529-69a5850fcdd7` |
| D, this layout (seed 5) | `284b180b`, `5181e680` |
| E (seed 6): its walls used | `3d64de70-d43f-4eba-840f-d97206fad482`, `9d309ac3-a6e4-4c76-978a-7b038d16e556` |
| F (seed 13) | `99a25d11`, `84fcf4ab` |
| the stethoscope, `inpaint_image_pro_flash` 96 x 96, 5 each | `bb164393`, `be4a5b92`, `c199a729` |

123 generations.

## The desk's bell (step 2; approved 2026-12-07)

`bell/`: two inpaints into the desk's picture (`inpaint_image_pro_flash`, 96 x 96, 5 each: s5 `ec755856-f5e9-495c-be95-b921fd5b386a`,
used; s13 `b7ccd6ea`), cut out by `cut.py`; **the game's bell is the user's own Paint edit,
`assets/source/things/desk-bell-by-hand.png` (magenta empty), never written by a tool**; struck, its button a row down. Her
hand on it: `assets/source/her/bell-tap/`. The handrail's bracket behind it taken out of the room (`steth/draw.py`; the user).

## The eye chart and the scale (step 2; approved 2026-12-07)

The chart is `tools/draw_eye_chart.py`'s (a list of rows). The scale's ragged edges are mended in the room (`steth/draw.py`) and it is
cut out of it as a piece of its own (`scale/cut.py`: `assets/source/things/med-scale.png`), laid back over itself for the pulse.

