# Deck 11's hot tub: its bubbling water

The secrets' refinement 15 (the user, 2026-12-05). `first.png` is the game's own tub as it stands on deck 11
(`hot-tub-w20` of the ship's atlas) in a 64 px cell, at (6, 20). One PixMiniMax loop, its first frame pinned as its last,
8 frames, 1 generation each; built by `tools/build_hot_tub.py` into `assets/ship/hot-tub/water.png`, of which only the
water and its bubbles are kept, the bubbles over the back rim's dark edge too (the user: "the water bubbles/foam has to
obscure the back rim"), and full-colour twins of its frames worked out of the wash so that it pulses.

"The water inside the hot tub bubbles and churns gently, small white bubbles and foam rising and moving across its surface
in a seamless loop. The tub's walls, rim and steps stay perfectly still." (subject "a round hot tub with blue tiled walls
and wooden steps, full of foaming water", view side)

| Try | Seed | Job | |
|---|---|---|---|
| `raw/w1/` | 1 | `cc9a74b5-9740-432a-878a-b8019069f59a` | **chosen** (the user, "1"), frames 0 to 7 |
| `raw/w2/` | 2 | `b52e815e-3d69-40fd-9547-77b5916cacbf` | |

Turned down (the user: "this really looks like foam now. It has to be a bubble bath, not a foam bath"): two redraws of
the tub with its foam heaped over the back rim, `edit_image_pro_flash`, 5 generations each, `foam/e1.png`
(`08c89bf2-28b8-4831-8fb8-973139b63f84`), `foam/e2.png` (`af33b558-9761-48da-b0e5-b5a67352c935`). What was wrong was the cut:
only the water's pixels had been kept, so the bubbles the loop drew over the back rim were thrown away.
