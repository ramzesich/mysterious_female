# Deck 10's officer who tosses his cap (`officer_10`)

The Refinement session's deck 10, the user, 2026-12-13: 10AT. The same man as before (character `38a6dad3-4a22-46ef-902d-b6acc1a11204`),
without the rolled paper he carried; bald under his cap (10BA; 10AZ short hair). In his own colours (the palette turns his
skin grey and red). **Built and approved 2026-12-13**, 81 generations.

Settled with the user: he strolls 54 to 70 m, stops, tosses his cap and catches it on his head; every second throw he drops it, it
rolls off ahead of him on its side (her trip, a real hit; a hop clears it), he after it, bent (run into, he bounces her). Her dash: he jams it
on and salutes. A tangerine while he strolls or tosses: caught in the cap and eaten. **While he is after the cap:** it
bounces off him, either way; on the cap, it bounces off a bit and the cap stops rolling.

| Picture | Job | How | Used |
|---|---|---|---|
| `tries/stand-80` | | his old stand on 80 x 80 (8 px either side, 16 over him) | |
| `tries/bare-1` | `64ff27c5-2f0a-43e6-8932-911748136faa` | `edit_image_pro_flash`, the paper out, seed 1, 5 | yes, as `on` |
| `tries/capoff-1` | `a1ecdc51-c9f6-4440-9f8f-f5267761e1ec` | from `bare-1`, short hair (10AZ), seed 2, 5 | no |
| `tries/capoff-2` | `b67e1820-be49-4ef6-a06c-fe2621b99cf3` | from `bare-1`, bald (10BA), seed 3, 5 | yes, as `off` |
| `tries/takeoff-1` | `bffcd4c1-d683-4bb6-a5f2-1c1ce98fabc9` | PixMiniMax `on` to `off`, 8 frames, seed 11, 1 | **approved** |
| `tries/toss-1` | `8115a8d9-3a42-442f-b7b0-3c0ad5e9376f` | PixMiniMax `off` to `on`, 16, seed 12, 2 | no: the cap stays flat |
| `tries/toss-2` | `5590d3dd-39c6-4ce0-9407-fb96ad6fb3e1` | the same, seed 13, 2; `clean_toss.py` to `toss/` | **approved** |
| `tries/miss-1` | `697f7c11-e988-49ad-97b3-c480ffcc300d` | PixMiniMax from `off`, no end, 16, seed 14, 2 | no: he hardly reaches |
| `tries/miss-2` | `9a37fe10-104f-4f88-a173-d0f919e3f8df` | the same, seed 15, 2 | **approved** (to frame 9, then `tries/bent`: its last frame without the cap) |
| `tries/walk-1` | `608d4c0c-39b8-4a7b-875d-3ab47e436b68` | PixMiniMax `on` to itself, 8, seed 21, 1: one leg only | no |
| `tries/walk-2` | `fb84cc15-32ca-41f1-8cda-bc8d215d7cfb` | from `walk-1/4` (mid-stride) to itself, 8, seed 31, 1 | no |
| `tries/walk-3` | `b35693f5-ab6b-41e7-b71c-3eb6dbc2e8ef` | the same, 12, seed 32, 2; 4.2 px a frame by the planted foot | **approved**, `walk/` |
| `tries/chase-1` | `bb2b480c-5406-4d3a-ae06-8ead03f7c295` | from `bent`, no end, 16, seed 22, 2; its loop 10 to 16, 8.4 px a frame | **approved**, `chase/` (two steps into it, then the loop of seven) |
| `tries/pickup-1` | `796e402a-cdb3-447d-8f07-88e1bec628c7` | from `miss-2/16` to `on`, 20, seed 23, 2; the cap 24 px ahead of him | **approved**, `pickup/` |
| `tries/cap-wheel-1` | `c90f1bd7-7046-45cb-865b-7d38f41ad84b` | edit of `cap-lying`, 5: cut off at the foot | no |
| `tries/cap-edge-1` | `41527930-fd5b-4c93-9413-533f11df5b40` | edit of `cap-40`: on its edge, its top to us, seed 41, 5 | no |
| `tries/cap-edge-2` | `a6397e72-0a70-4f6e-87c6-63d3625d4416` | the same, its open underside to us, seed 42, 5 | the look of `wheel/` (`cap_wheel.py`), **approved** |
| `tries/catch-1`, `-2` | `0e287fe6-84ed-4e62-9fa6-bae9435c83c4`, `667c137b-6f41-4c11-92ae-3b12cea00871` | PixMiniMax from `on`, no end, 8, seeds 52, 53, 1 each: hair grown back; the wrong grip | no |
| `tries/salute-1` | `94085054-c1c6-4af4-b052-a6b00353e781` | PixMiniMax `on` to itself, 12, seed 54, 2: his left hand | no |
| `tries/salute-pose-1` | `5499065e-e362-4e4b-bf51-84b595a7bce0` | edit of `on-80`, seed 61, 5: his hand over his face | no |
| `tries/salute-pose-2` | `314c01e1-3063-40ff-a726-d57f2c64860b` | the same, seed 63, 5; the ground in his arm's crook cleared (`clean.py`): `tries/salute` | **approved** |
| `tries/salute-2` | `ec3d1c34-2a23-4ff8-918a-5dc3be0d8531` | PixMiniMax `on` to `salute`, 4, seed 81, 1. **Frame 2 is never used: his arm straight out in front** | **approved**: 1, 3, 4, and back |
| `tries/hold-1` | `9e8564e3-1f1a-4652-adf2-66413f21252e` | edit of `on-80`: his palm held out, seed 51, 5: `tries/hold` | **approved** |
| `tries/bowl-1` | `9e99816e-8b76-4a42-a900-39d7d3e79da9` | edit of `off-80`: the cap a bowl in both hands, seed 62, 5: `tries/bowl` | **approved** |
| `tries/flip-1` | `77a0436f-9c61-455a-b61f-6836da54f2cf` | PixMiniMax `off` to `bowl`, 4, seed 71, 1 | **approved**, after `takeoff-1` 3 to 6 |
| `tries/take-1` | `0f60296d-4cad-44fd-9ee5-34fdfebaa6e1` | PixMiniMax `bowl` to `hold`, 12, seed 72, 2 | **approved**, without 6 and 7 |
| `tries/bite-1` | `83729ce3-e25e-4ae1-a95d-70d0d9a55234` | PixMiniMax `hold` to itself, 8, seed 73, 1 | **approved**, three rounds |
| `tries/back-1` | `287c3c4d-ca2f-488f-8ad4-488ae9033202` | edit of `back-80` (his old back view): the paper out, seed 91, 5 | **approved**, `back.png` |

`setup.py` writes his folder `../officer_10/` and the cap's sheet; `old/` is his folder as it was. His hand in each frame of his eating: `FISTS.officer_10`
in `src/world/people.js`.

`clean_clips.py`: the walk's flickering buttons out, the chase's loop. `cap_wheel.py`: the cap rolling on its side
(the user: "The cap cannot roll like this. It should roll on its side": tumbling over itself in profile was turned down).

`clean.py`: the old far elbow's three px out of both stills, and both on one 112 x 112 canvas (feet's last row 108).
