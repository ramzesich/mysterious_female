# The art auction's crates (deck 7, the midship flight up, until region 4)

The user, 2026-12-06, shown the two crates drawn in code (`crate-big`, an orange square on each that read as a
tangerine): "those are not breakable? Proper auction crates have to be generated and placed there". They stay what
they were (props in the way with the easel and the ART AUCTION sign, `blk_auction`, gone when region 4 opens), not
breakable.

PixelLab `create_image_pro_flash`, 64 x 52, 5 generations each, the style picture deck 8's approved auction cart
(`assets/source/things/auction-cart.png`), so the two auction sets are one:

| Try | Job id | Seed | Asked for |
|---|---|---|---|
| 1 (`try-1.png`) **used** | `2e9ca066-11b3-45f5-aa2c-b425b99cc6f0` | 21 | two plywood art crates with pine battens, stencilled wine glass and THIS WAY UP arrows |
| 2 (`try-2.png`) | `920dddc3-9aaa-4097-83cd-228ad2c45b4f` | 22 | the same words |
| 3 (`try-3.png`) | `5faa2a98-357c-4f9b-982b-a7353c023d17` | 23 | a tall one and a wide one, FRAGILE, red lot tags (the word a scribble, the tags read as stains) |

In all, 15 generations. The user: "Try 1, but let's fix the arrows and the glasses, they are distorted": `mend.py`
paints the generator's stencils out with each panel's own grain and draws them again by pixels in their navy (two
arrows with triangular heads over a bar, a symmetric glass), `crates.png`. Then "can you open the glass image for me,
1x, in Paint?": **`crates-by-hand.png` is the user's** (magenta #FF00FF empty; 21 px of the glasses touched up; never
written by a tool). `mend.py` makes the game's `assets/ship/auction-crates.png` from it (magenta to transparent), loaded
as `auction-crates`, placed as one prop (`prop_auction_1`, 105.9 m) where the two drawn ones stood, in full colour as
the easel and the sign. Start place `auction7`. (**Washed 12% since 2026-12-07**, the user, with the
easel: `mend.py`; the sign in full colour still.)

**Since 2026-12-18 (the stairs' blockers, 6: "Let's put those crates on the steps") the game shows small boxes cut from it**,
`assets/ship/auction-box-glass.png` and `auction-box-arrows.png`, 19 x 20 with an empty column on the right (an even width
lands on whole px): `mend.py` leaves out whole rows and columns of the user's picture and changes none of its pixels, so that
a box stands on a step, which gives 11 px. No wash (the user: "Give the crates their original tone"); the rail's glass in front
of them lightens them a little, as everything on the stairs. The whole picture, `assets/ship/auction-crates.png`, is gone from
the game. Placed as `prop_auction_box_2`, `_5`, `_8`, `_11` (tools/population.py).
