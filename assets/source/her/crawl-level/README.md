# Her crawl, level

The user, 2026-12-07: "Let's generate a better crawling animation. Right now it is not leveled well". In the old one
(`../crawl/`, kept: the gag under the drill's boat starts from its first frame) only a shoe's tip was on the floor.

| File | What | PixelLab |
|---|---|---|
| `rough.png` | The old crawl's first frame on a green set with a floor (row 76) | |
| `still1.png`, `still2.png` | Her on all fours, level (`edit_image_pro_flash`, seeds 1 and 2; 5 generations each); the second is used | 662d79c4-5c34-48f4-9b22-b26bce64b30d, 691b33ae-9544-4613-82a1-44db78db84c3 |
| `start.png` | `still2.png`, its green set flat again | |
| `a/` | PixMiniMax from `rough.png`, 16 frames, seed 3 (2): short steps | 1e8d79e5-ab45-48f7-b439-2c0dac48102e |
| `b/` | From `start.png`, 24 frames, seed 5 (2), long strides: no clean loop | 68e33639-9559-4d3c-89a5-aef4ff22289a |
| `c/` | **Used**: from `start.png`, 16 frames, seed 11 (2): an exact loop of 8 | 9dc7a693-7653-4fa1-8691-a2be820c6305 |
| `0.png` to `7.png` | `cut.py`: `c`'s frames 8, 1 to 7, cut out of the green, in the old crawl's colours, her shins brought down to the floor | |

Built by `tools/build_sprites.py` (`crawl`, row 75 of each frame on the floor), 20 frames a second (`VERBS.crawlFps`); then
`tools/build_balconies.py`, `build_heads.py` (its heads by hand) and `build_shaft.py` (the slide's two ends are its first frame).
