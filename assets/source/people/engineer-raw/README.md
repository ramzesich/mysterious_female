# The engineer's coffee, book and point (deck 12; the user, 2026-12-19: "The coffee handoff animation should be done properly"; approved)

He had drunk from a blue can, a head bigger, after the cup slid through the air. Now every clip starts from the frame he stands in: `sets.py` composes the game's own frames on green (`set-coffee.png` with Bumbusik holding her saucer 32 px before him, `set-him.png`),
`cut.py` cuts the raw frames into `../engineer/` (`take`, `sip`, `back`, `give`, `give-back`, `point`), everything that does not move his still's own, the cup in its own colours (`own` in `tools/cast.py`). The cup on her saucer, the bare saucer and the empty cup are the game's
(`coffee-saucer`, `-bare`, `-empty` in `assets/source/things/`, by rule from the user's `coffee-cup-by-hand.png`), his book too, behind his fingers (`ENGINEER` in `src/world/topdeck.js`). About 8 cents, all PixMiniMax, right first time.

| `tries/` | Job |
|---|---|
| `cup/` (24 frames, pinned to its start) | d0e18a74-13d5-4774-bca9-4039470a71e3 |
| `book/` (12, its ground changes colour: cut by each frame's corner) | ce74fa03-e3c2-4b98-b27b-a9869a12225f |
| `point/` (12, pinned) | 43bebee6-437b-4d09-a767-68847249df5e |

After a change: `cut.py`, `tools/build_things.py`, `tools/build_people.py`, `tools/build_ship_map.py`, `tools/build_heads.py`. `loads.coffee`, `region8`.
