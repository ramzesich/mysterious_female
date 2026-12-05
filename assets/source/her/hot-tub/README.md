# Her soak in deck 11's hot tub

The secrets' refinement 15 (the user, 2026-12-05: "Her animation; the hot tub's animation"; the plan: up the steps, over the
rim and in; soaking, her arm along the rim; out the same way). PixMiniMax clips at 128 px made on a green copy of the
game's own picture of the spot (`make_start.py`: `spot-bare.png`, `spot-her.png`, `spot-her-left.png`; `set.png`,
`set-green.png`; `start-green.png` her stand at the steps' foot facing aft, `end-left-green.png` the same facing forward),
`no_background` false; cut out by colour (`cut.py`), set to her sheet's colours by `tools/build_hot_tub.py`.

| Clip | Try | Job | First / last frame | Gens | |
|---|---|---|---|---|---|
| in | `raw/i1/` | `c7e16f2e-8d1d-4a29-9c77-7a02b7c41d17` | `start-green.png` / free | 2 | **chosen** (the user, "1") |
| in | `raw/i2/` | `27f28278-82f4-46cd-a50f-03518e73b5d2` | the same | 2 | |
| soak | `raw/s1/` | `1503fc00-d167-4ecf-81df-d18d31c80838` | i1's last (`soak-start-green.png`), both ends | 1 | |
| soak | `raw/s2/` | `3aa0a369-fc46-44da-9ea2-bc588740e5a8` | the same | 1 | **chosen** ("Soak 2"), frames 0 to 7 |
| out | `raw/o1/` | `8b52bebb-48c0-4db2-a764-c1e8d199b61d` | i1's last / `start-green.png` | 2 | the set recoloured in 7 frames |
| out | `raw/o2/` | `f4c8c000-61a0-409f-ab29-26c7c91418df` | the same | 2 | frames 0 to 6 used (up onto the rim); she went down the steps backwards |
| down | `raw/d1/` | `e630f24f-9a55-4b7c-bba5-959050198364` | o2's frame 6 (`rim-green.png`) / `end-left-green.png` | 2 | the set recoloured in 10 frames |
| down | `raw/d2/` | `247d1fce-5859-4dab-b2c3-a9910f6c4bf4` | the same | 2 | the set recoloured in 6 frames |
| down | `raw/d3/` | `f15a581c-2fda-4590-aea5-6fec07491bd9` | the same | 2 | **used**, frames 1 to 16 (the user: "rotating her and walking down") |
| down | `raw/d4/` | `42518169-adc4-4a59-a26f-e972bb8d9741` | the same | 2 | the set recoloured in 8 frames |

Prompts (subject "a young woman with long dark hair in a white blouse and navy skirt ...", view side, direction east):

- in: "She walks forward to the hot tub, climbs up the three wooden steps on its left side, sits down on the tub's rim,
  swings her legs over into the water and slowly lowers herself in until she sits in the water up to her shoulders, her
  arms resting along the rim, relaxed. Seen from the side the whole time. The tub, the steps and everything else stay
  exactly where they are."
- soak: "She relaxes in the warm water: she slowly leans her head back against the rim with her eyes closed and a content
  smile, breathes slowly, then comes back to the same pose, her arm resting along the rim the whole time. ..."
- out: "She gets out of the hot tub: she pushes herself up from the water, sits on the tub's rim, swings her legs back
  over to the steps on the left, climbs down the three wooden steps and stands at their foot, facing right. ..."
- down: "Sitting on the hot tub's rim, she swings her legs over to the steps on the left, stands up on the top step and
  turns around to face left, then walks forward down the three wooden steps facing the way she goes, and stands at
  their foot facing left. ..."

Checked frame by frame: she is cut out whole in every frame used, her first frame of `in` and her last of `out` her own
stand (aft, forward); her feet on the floor, on each tread, on the top step as she turns. The frame of i1 thought at
first to have a foot in the bottom step is her back foot lifting off the floor (no mend).
