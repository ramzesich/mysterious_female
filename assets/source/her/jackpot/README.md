# Her pull at the jackpot machine's lever (deck 7, the casino)

The secrets' refinement 16 (the user, 2026-12-06: "the lever has to be on the side of the machine, she has to stand close
to it, pull it. This way, when the three tangerines fall, they don't fall on top of her, they fall nearby"; then: "Can
you place the lever at the exact same spot where the other levers are?"). She stands 39 px aft of the pair's middle
facing forward, the right machine's lever (its own pivot and housing, its knob 40 px over the floor) just ahead of her.

The clip used is her own character's ("Bumbusik (final)", `ebd5dadc-1318-4717-b0c0-6f429a7a58f0`), east, skeleton-v3
with poses written for it: `../lever-pull/0..11.png`, built into her sheet as `lever-pull` (tools/build_sprites.py, each
frame on its lowest pixel). Her fist, measured frame by frame: 31, 38, 38, 36.5, 32, 28, 27, 27, 27 px over the floor
(frames 0 to 8; 9 lets go): the knob comes down with it (`JACKPOT.grip` in src/config.js: 0, 2, 2, 4, 8, 12, 14, 14, 14).

| Try | What | PixelLab | Gens | |
|---|---|---|---|---|
| `raw/p1/` | PixMiniMax on the green copy of the spot (`make_start.py`: `start-green.png`) | `c1e479d7-e479-4337-945a-6a83eb598876` | 2 | the set came back navy in every frame: could not be cut |
| `raw/p2/` | the same, other words | `e3c36522-5241-4647-bade-d4fc256e5a99` | 2 | the set kept; her fist 5 px off the knob at the pull's bottom |
| `raw/p3/` | p1's words, the last frame pinned to the start | `00e9a9ed-d8ec-4477-a012-b184ad61d672` | 2 | the set flashed red, teal, yellow ("slot machine": jackpot lights) |
| `raw/p4/` | the same, seed 4242 | `0f0de4d6-6090-43ee-9208-be95c10e39b2` | 2 | the same |
| `raw/k1/` | her character by poses, "pulls a lever down" | `bd959079-53a8-4343-bbfe-7ae1ca2d766b`, group `9ed87ef4-4752-4a99-8a34-16ede8fe55df` | 3 | drew the lever as a pole to the floor: a walking stick (never name the thing) |
| `raw/k2/` | the same poses, "reaches out, fist tugs down" | `cdfc31a2-960c-456f-9113-7e412aaa66e8`, group `de7e0adf-fbe4-4d60-a44f-7495e2538170` | 3 | clean; her grip 34 px up, for a lever moved lower (shown, then the user wanted it where the others are) |
| `../lever-pull/` | the same, her hand to 0.17 up at the grip | `b9b922dd-5bd2-479c-9898-22bbf0981383`, group `eead6a58-517c-4b34-a923-5d8bf2b32a2e` | 3 | **used** (approved) |

The spot's pictures (`spot-bare.png`, `spot-her.png`, the renderer's snapshot halved; the camera at x 7589, y 971.5)
and `make_start.py`'s start pictures are kept for the PixMiniMax tries. Checked frame by frame beside her standing
sprite: her height (59 px), both feet on one row in all twelve frames, her fist over the knob from frame 1 to 8, the
knob's red at the fist's edge and the shaft under it. In all, 17 generations.
