# The new kid with the water gun (2026-12-05, row 87 and the pool kid made again)

The user, 2026-12-05: "I don't like the kid's look. We'll generate another kid. The water gun has to be hold
horizontally. The gun has to look something like on this image. The kid will be updated in all of its locations on the
ship." Of his look: "Nothing specific about the look. Just a kid, same age, a smirk on his face as he shoots water".
Not peeing: "it has to be 100% clear that that is a kid with his water gun, it has to hold it properly".

He replaces the pool kid (`kid` in `tools/cast.py`, `59b5cce6-5f2e-45c3-8334-7b2f1eec96c4`) everywhere: deck 11's hot tub
(`npc_kid_tub`, near-catch 5), deck 11's pool deck (`npc_kid`: walk, squirt, the cone), deck 9's swinging door at
159.6 m (`haz_swing_9`), and deck 6's sticker door (row 87, peeking out of it, his back half behind the leaf: A).

The gun: the user's product photo, kept in `reference/kid-gun/` (git-ignored), its lettering painted out
(`reference/kid-gun/clean.py`) before it went to PixelLab.

## Tries (pro characters, side view, in the Splash Academy king's style `bca491aa`, 10 generations each)

| Try | Id | Look |
|---|---|---|
| A | `670d30f6-36f2-4a3d-a584-727408e98890` | brown hair, white and navy striped tee, blue shorts |
| B | `aadbd9aa-8895-4efb-bdde-f5c9ea240ff7` | blond hair, orange tee, green shorts |
| C | `0edb1bea-7a55-4368-b021-e557bc0d2808` | dark curly hair, yellow tank top, red swim shorts |

**B chosen** (the user, 2026-12-05). At the game's size by `shrunk(..., 0.76, canvas)` as the old kid (45 px, head about
16 px: `compare.py`, `compare.png`).

## His clips (`clips/`; raw in `clips/raw/`, cleaned by `clips/cut.py` into `assets/source/people/kid2/<clip>/`)

All from `clips/start64.png` (try B's east view on a 64 px canvas, 1 px right, 2 down), PixMiniMax, transparent.

| Clip | Job | Gens | Frames kept | Notes |
|---|---|---|---|---|
| walk | `71e06369-60c6-45f1-993b-0b233c6cec7f` | 1 | 0-7 (pinned to the start) | the generator's squirt at the nozzle cut (`--level`) |
| idle | `8634655b-5316-4c23-886f-69ceb9e2f8e0` | 1 | 0-3 (pinned) | two specks cut |
| squirt | `ed5126dd-9b92-4e0b-bd37-80088e0ae924` | 1 | 0-4, 6-8 (pinned) | the smirk in 3-6; frame 4 held while the jet runs; raw 5 left out (its tank redrawn pale) |
| cone pose | `bf791b84-b9cb-4edb-8cf7-8123102d12b8` | 5 | `raw/cone-pose-s7.png` | `edit_image_pro_flash` seed 7: the cone at his mouth, the gun tucked under his arm |
| eat | `b268db14-9c41-4afd-a136-746067649e56` | 2 | 0-12 | from the cone pose: licks, the swirl smaller, a bite |
| gull pose | `514fa565-6a74-409a-9d5a-a79622912fd9` | 5 | `raw/up-pose-s7.png` | seed 7: the gun up at about 60 degrees, looking up |
| raise | `c8e07b38-30c8-4e51-b996-2b5c3a93bd29` | 1 | 0, 2-8 (start to the gull pose) | raw 1 left out (water drawn off the nozzle); lowered by playing it back |
| squirtup | `615c6b32-0308-4b53-bfa9-ce7f5865029b` | 1 | 0, 1, 3, 5-8 (pinned to the gull pose) | raw 2 and 4 left out (spray at the nozzle) |

17 generations on the clips; 47 on the kid so far. `clips/strips.py` (one strip per clip at the game's size, `strips.png`,
GIFs in `clips/gif/`); his door clip composed over the place: `docs/part-11-round-3/deck6/r87_kid_play.py`.
