# Her ride on the kids' pool's slide (deck 12)

The secrets' refinement 11 (the user, 2026-12-05: "analyze the water sliding animation carefully, and let's generate
something that looks good and with seamless transition"). Built by `tools/build_slide_ride.py` into
`assets/ship/slide/ride.png` + `ride.json`; played by `slide()` in `src/world/bow.js` (`SLIDE_RIDE` in the config).

## The place

- `spot-with.png`, `spot-without.png`, `spot-bare.png`: the running game's own picture of the spot (renderer snapshot at
  game px): her standing at x 3544 at the ladder's foot facing forward; her hidden; the slide hidden too. Where the last
  two differ is the slide's own pixels (her legs go behind them as she climbs).
- `make_start.py`: cuts the 128 x 128 box (world x 3436 to 3564, the slide's left on its column 36, the floor on its row
  112), makes `set.png`, the green copy `set-green.png` (lightness kept, so the shapes stay) and the start picture
  `start-green.png` (her sheet's frame 0, turned to face forward, where the game has her).
- `cut.py`: her frames cut off the green by colour (a pixel is the set's when its green stands 12 over its red and blue;
  her largest piece kept, holes not filled).

## The jobs (PixelLab)

| What | Tool | Job | Chosen |
|---|---|---|---|
| Her seat at the chute's top, try 1 (`tries/top1.png`) | `edit_image_pro_flash`, seed 5 | 15b706da-f4ca-4247-bca6-7015e5cf203a | **yes**, moved 1 px right (`top-her.png`, `end-green.png`) |
| Her seat at the top, try 2 (`tries/top2.png`) | `edit_image_pro_flash`, seed 9 | 2f811ebe-70bc-4e81-9b9b-5c852e6f7693 | |
| The climb, try c1 (`raw/c1/`, 16 frames + the start) | `animate_image_pixminimax`, `start-green.png` to `end-green.png`, seed 21 | 3717ff13-e565-45da-a93e-b4fe4f68263e | **yes** |
| The climb, try c2 (`raw/c2/`) | the same, seed 34 | d95c0a93-af9d-49a1-bd2e-2b85b4edbc6a | |
| The ride down, try d1 (`raw/d1/`, 8 frames + the start) | `animate_image_pixminimax`, `end-green.png` to `foot-green.png` (her seat moved to the chute's foot, x 44), seed 41 | 0243b5e0-83d5-4040-bdf5-ac31a32621d8 | **yes** (her body leans with the chute, legs along it) |
| The ride down, try d2 (`raw/d2/`) | the same, seed 52 | 0372acaf-aece-4f5f-891e-ad32ea4c4fa3 | (her legs level out near the foot: a wobble) |

Prompts. c1: "She grips the ladder's rails and climbs up the ladder step by step, hand over hand, her feet on the rungs,
seen from the side, then at the top she swings her legs over onto the chute and sits down facing left, ready to slide.
The slide and the green background stay still." d1: "She slides down the chute sitting, her bottom staying in the chute
the whole way, her body leaning with the chute's slope so her straight legs lie along the chute as it curves down, hands
at her sides, hair streaming back. The slide and the green background stay still." (Both: view side, direction west,
"a young woman with long dark hair in a white blouse and a navy skirt".) 18 generations in all.

## In the game

- c1's 17 pictures, then d1's frames 1 to 8 (its frame 0 is c1's last, 16 px apart); each off colour (eight near shades)
  set to the nearest of her sheet's.
- **Her legs behind the slide as she climbs** (the user, 2026-12-05, circling the knees on its rails and over its
  chute's edge): in the climb's frames 0 to 13 her leg pixels (under the skirt's hem, and every piece of skin not by her
  blouse, with its outline) are left out wherever the slide is under them. From frame 14 she steps into the chute, legs
  in front as all the way down.
- The climb at 10 frames a second, a beat seated at the top, the ride timed by her path down the chute (measured in its
  frames) under a steady pull, 0.6 s; off the chute's foot her last frame flies on in an arc and, where its seat meets
  the water, the game's own entry takes her (her swim with the swimmers' badge, "Brrrr!" and out without).

`tries/` holds the strips and GIFs shown to the user.
