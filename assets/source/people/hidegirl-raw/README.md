# Deck 10's girl at hide-and-seek (`hidegirl`)

The Refinement session's deck 10, the user, 2026-12-13 (`docs/part-11-round-3-log.md`, deck 10's section): 10AL "he hides
behind her", the girl with pigtails, **10AO** of two. Every picture and clip approved. 53 generations. In her own colours.

| Picture | Job | How | Used |
|---|---|---|---|
| `tries/A-*` | character `b80bcfa8-a62f-4035-9ae8-107e77bbc0d3` | `create_character` pro, the armbands kid's style (`f3ab4a14`), 64 px, side | **yes: 10AO** |
| `tries/B-*` | character `e985e13c-2f3c-4086-9303-8265e06d3b93` | the same, the Splash king's style (`bca491aa`) | no (10AP) |
| `pad/*.png` | | A's views shrunk once to 0.66 (`shrunk` in `tools/build_people.py`): 40 px, on 64 x 64, her feet on row 61; **every clip made at that size**, never shrunk after | east: her stand; north: her back |
| `raw/hush-1`, `hush-2` | `e69a4559-3036-44af-81ce-1a6eda793226`, `f49b4077-3f49-45fc-a9ae-6d9aea3ae367` | `edit_image_pro_flash` of south, of east: a finger at her lips | 2: the sneak's first frame, her crouch |
| `raw/hush-3`, `hush-4` | `c9b481ce-353c-40be-acaa-86b9e1d2aaaf`, `17731426-3202-43df-bef0-a82463fe8c23` | `hush-1` standing tall (the railing's bar ran across her finger): her legs came far too long | 4, 11 plain rows taken out of her legs: **`hush-4-cut11`** |
| `raw/sneak-1`, `-2` | `5462c3ea-61cd-4c6d-9b21-fae3de32b865`, `e20fac13-cbea-4c3a-a528-10af092bc06d` | PixMiniMax, `hush-2` pinned to itself, 8 frames, seeds 71, 72 | **1** |
| `raw/tiptoe-1` | `5d475ad0-e5c8-4003-9c1c-2650bf99658e` | from her stand: a run, with specks | no |
| `raw/peek-1`, `-2`, `-3` | `192ad252-4abf-47bf-9c4a-d2a25c24deba`, `47415e80-b883-4fd3-8d41-732501a6c6aa`, `5cf4c6b5-e7b4-4b1c-9f3e-96f3929435df` | PixMiniMax, east pinned to itself | **2** (1 bent so low that the railing's bar crossed her eyes) |
| `raw/start-1` | `2c89c74e-fa63-4726-9cd3-5511f847792c` | the same, 8 frames, seed 63 | **yes** |
| `raw/look-1`, `-2` | `31071e74-aeda-4841-820a-ec8de2faa73e`, `c5389ab6-3a45-4e98-8a96-fc71c1fc9156` | the same, 12 frames, seeds 64, 74 | **2**, its first three (1 drew a pebble rolling by) |

**Mind the railing:** on the atrium's walks its gold bar is 21 and 22 px over the floor, across a small child's face: a
gesture at the mouth, or a peek, is made with the eyes and the hand above it.

`setup.py` writes her folder `../hidegirl/`; then `python tools/build_people.py` and `python tools/build_heads.py`. In the
game: `src/world/hidegirl.js`, `HIDEGIRL` in `src/config.js`, `HIDERS` in `tools/population.py`.
