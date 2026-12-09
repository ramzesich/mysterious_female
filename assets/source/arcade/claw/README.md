# The claw machine's close-up (the Arcade, deck 7; the user, 2026-12-09)

A mini game played on a close-up screen (IG, IS): ← → steer the claw, E or Space drops it (IJ); aim plus the claw's luck (IO);
free goes (IP); the toy car is the prize (the feather toy went to Entourage's air hockey table in its place), and only the car
can reach the drop box; a plush always slips back (the user: "all of the plushes shall be drawn separately, in complete").

`python fetch.py <name> <job> ...` downloads single pictures into `tries/`.

| Piece | Made from | Job(s) | Generations |
|---|---|---|---|
| The rough (`roughs.py`, `cabinet-rough.png`) and its redraws `cab-1` to `cab-4` | `edit_image_pro_flash` of the rough; "This one looks exactly like your rough" (not used) | `0d764d1d`, `ceae5e90`, `fca76066`, `0af36224` | 24 |
| **The cabinet: `real-2` (IZ)**; `real-1`, `real-3` not picked | `create_image_pro_flash` 104 x 128, a real claw machine | `f7d4abf6`, `445009a8` (**used**), `cc2ae32c` | 18 |
| **Widened: `wide-1`** (`widen.py`: cut in three where plain, 16 px gaps and the old door inpainted); `wide-2` drew a second door | `inpaint_image_pro_flash` | `844810ec` (**used**), `c4c79ee0` | 12 |
| `cabinet.png` (`narrow.py`): the drop box narrowed to 22 px, the door (`door.png`) under it, its bottom band wall to wall | by its own pixels | | 0 |
| Plush heaps `heap-1`, `heap-2` (first look), `heap-3` (whole toys, the style of the plushes), `heap-4` (other toys) | `create_image_pro_flash` | `196ea3b2`, `c21f12f5`, `0944beb8`, `70154b40` | 20 |
| **The plushes: `row-1`** (six apart, cut by `plushes.py` into `plush-<name>.png`, the bear's eye mended); `row-2` not used | `create_image_pro_flash` 128 x 28 styled on heap-3 | `9d40c39d` (**used**), `4a8d6d50` | 12 |
| The first claw `crane-1`, `crane-1-shut` (too big) | `create_image_pro_flash`, `edit_image_pro_flash` | `5c34faa7`, `662d39b3` | 10 |
| **The claw: `crane-s1`** (open, padded to `crane-s1-32.png`); `crane-s2` as big as before; `crane-s1-shut` "too deformed" | `create_image_pro_flash` 24 x 48, `edit_image_pro_flash` | `69a8efe8` (**used**), `40a8a1d4`, `36b459ed` | 15 |
| **The claw shut: `claw-shut-by-hand.png`, the user's own Paint edit (magenta #FF00FF empty): never written by a tool** | the user | | |
| The car: `car-small.png`, its close-up shrunk by majority colour to 17 x 16 (`car-shrunk.png`, 24 x 22, was too big) | no generation | | 0 |

| The world's machine: `world.png` by `small.py` from **`small-3`** (the user's pick: its claw's right prong mirrored from the left, `small-1`'s prize door under its drop box); `small-1`, `small-2` not picked; the shrink of the close-up (`at-rest.png`) "looks horrible" | `edit_image_pro_flash` x2 of the shrink, `create_image_pro_flash` 56 x 64 styled on `style-corner.png` | `e965fd6c`, `5e16d90b`, `6bfaf23b` (**used**) | 15 |

141 generations in all. Built by `tools/build_claw.py` into `assets/ship/claw/`.
