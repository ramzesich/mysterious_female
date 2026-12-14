# The Garden Cafe's buffet and its tables (deck 11; part 11's row 34, 2026-12-14)

After the user's photo of the room inside (`deck_11_dining_area_inside.heic`, not in the repo): white tiled counters under a pale stone top, glass
guards under a lit strip, dark green hanging signs, oak and lattice-glass screens, blue chairs, oak tables on a dark column with a round red base.
(The two photos "near the pool" are another place, the user, 2026-12-14.) Drawn flat by rule at the game's size, redrawn in place by PixelLab.

| File | What | Job |
|---|---|---|
| `rough.py`, `rough.png` | Eight pieces on one sheet (`BOXES`): five stalls, the tray stand, the screen, the tiled wall | |
| `gen/sheet-a.png` | Try 1, its edges soft: not used | 80b4f648-3da0-461d-b207-51fd7fa806f0 |
| `gen/sheet-b.png` | Try 2, used | 59593db3-3f93-4477-a98d-09e095744f7f |
| `gen/inp-1.png` (`inp-src.png`, `inp-mask.png`) | The pasta's and the bakery's food made again on it | 9942c939-8da9-4d96-b2f3-db02eb8827a7 |
| `cut.py` | Cuts the eight into `cut/` (the glass from lavender to pale blue, the first sheet's two heat lamps laid back) | |
| `rough_set.py`, `gen/set-rough.png` | The chair and the table in strict profile | |
| `gen/set-1.png` | Try 1, not used | 00c24c20-6ec1-40f2-b79f-e0fb7aefe5c1 |
| `gen/set-2.png` | Try 2, used; `cut_set.py` cuts it, the seat 2 px lower | 4eed8ad9-455e-4210-9840-5c94fd24e3ec |

37 generations. The mock-up: `docs/part-11-round-3/deck11/caf_mock.py`.
