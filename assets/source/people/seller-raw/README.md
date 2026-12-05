# The Stardust balcony's popsicle seller (row 91, 2026-12-05)

The plan's row 91: an ice-cream seller with a tray on a strap walks the balcony's aisle and stops at two rows where
someone sits, his back to us, handing one over; walking, he bounces her; his hands are full: at a tangerine he turns his
back. The user's look "X" (an old-time vendor), "but we already have cones in the game. Let him sell popsicles instead";
of two tries, "B". PixelLab, balance before 5,536.

| What | Tool | Id / job | Cost | Used |
|---|---|---|---|---|
| try A (bow tie, paper cap) | `create_character` pro, 64, side, style `3ed991ae-…` (the drill's officer) | `fc9459c9-e9b6-44b0-a964-c227e2e65a6f` | 10 | no |
| try B (moustache, soda-fountain cap) | the same | `623a3f1b-127e-479e-a732-c0951d1a7523` | 10 | **yes**: `../seller/stand.png` (east), `back.png` (north), `front.png` (south) |
| walk-a, walk-b | `animate_image_pixminimax` from stand to stand, 8 | `7c9b60e0-…`, `8306ffd4-…` | 1 each | no: one step out of standing and back ("He walks like a sleepwalker ... half of the walk just isn't generated") |
| walk-c | pixminimax from `stride.png` (walk-a's frame 3) to itself, 8 | `47b523eb-2a4c-45d5-9d37-251d016c11c6` | 1 | no |
| walk-d | the same, 12 | `1930f474-d1a1-418c-858d-0fc15628d587` | 2 | **yes**: `../seller/walk/` 0..11 (a full cycle, each leg in turn; 3.5 px a frame by his planted foot) |
| hand-a | pixminimax from `back.png`, 8 | `bb871d34-…` | 1 | no |
| hand-b | the same | `1cc23aed-6520-4dd7-aeae-3728034f2f5a` | 1 | **yes**, mirrored: `../seller/hand/` 0..7 (the hand toward the guest, on his stage side) |

`tries/` the two tries' four views; `tries.png`, `clips-tries.png`, `walk-tries-2.png` side by side; `usher-clips.png` the
usher's for comparison. 26 generations in all.
