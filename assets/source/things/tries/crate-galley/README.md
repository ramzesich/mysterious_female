# The galley's crate (deck 5, inside the galley; the secrets' refinement 19)

The user, 2026-12-06: "Let's take care of this one (galley)" (the other crates, `crate-big` drawn in code, shown after);
"I want this crate be moved to the left a bit, and also have smaller dimensions". Mock-ups of three sizes on the game's
own picture of the place (`spot.png`, the renderer's snapshot halved, the crate hidden): B, 20 x 17. Then:

| File | What | PixelLab | Gens | |
|---|---|---|---|---|
| `try1.png` | a small closed pine crate, strict side view, at its size (20 x 20 canvas) | `c3fc21aa-df38-45a3-a668-dd67601b7d63` (Pro Flash) | 5 | a heavy black outline |
| `try2-style.png` | the same words, the galley's flour sacks (20 x 20 of `spot.png`) as its style, their colours not taken | `b30064ba-8e79-4bef-98e9-8fd05c5508d0` (Pro Flash) | 5 | **chosen** ("2, 18") |

In all, 10 generations.

"Let's draw a tangerine on its side, in the center": of the game's own tangerine (10 px) and a painted one (7 px, flat,
15% into the wood), "B". `make.py` writes `assets/ship/crate-galley.png` (20 x 18) from try 2 and the painted tangerine;
the game loads it as `crate-galley`. The crate stands 18 px in from the room's left wall (was 36), its two tangerines
with it.

**Its break** (the user: "When we dash and break the crate, I want a small animation. With splinters, that vanish
shortly after", and "The tangerines are not picked up automatically when the crate breaks. There has to be some small
delay"): `animatic.py` over `spot.png`, approved ("Looks good to me"); played by `CrateBreak` (src/world/crate.js,
`CRATE` in the config) by the same numbers: its own picture in pieces (two posts, six bits of plank) and nine splinters
of its wood, most the way her dash goes, tumbling by quarter turns, a post lying down, stopped by the walls, 0.65 s on
the floor and faded, gone by 1.5 s; the two tangerines hop out toward where she came from, 15 and 28 px, and are hers
0.5 s after each lands.
