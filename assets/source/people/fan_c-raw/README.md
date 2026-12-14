# The fan on the aft stairs (`blk_fan_c`, deck 10, 195 m)

The Refinement session, 2026-12-14: 10BH, the user of the old one (he stood beside the stairs): "What's this guy's purpose here?". The same man as
in the Sports Bar (`../fan_c/`), on the palette as he is there. Built and approved in play. 12 generations.

| Picture | Job | How | Used |
|---|---|---|---|
| `tries/in` | | his stand by steps of the game's size, in a colour he doesn't wear | |
| `tries/sit-1` | `525080f9-bf12-4736-a3bb-e88ff2fac0f3` | `edit_image_pro_flash` of `in`, seed 1, 5 | **yes** |
| `tries/sit-2` | `1da21dbf-e743-4057-b93a-b69e568edf55` | the same, cheering, seed 2, 5 | no: the cheer came from `sit-1`, so that he stays on his step |
| `tries/cheer-1` | `483bebaa-6e1e-43e9-95f9-474a071639eb` | PixMiniMax `sit-1` to itself, 12, seed 1, 1 | **yes** |
| `tries/drink-1` | `9889f919-b11e-4edb-915d-af9ed812d43c` | the same, seed 2, 1 | **yes** |

`clean.py`: two rows out of his shins, so that his bottom is one of the stairs' 8 px steps over his feet: `clips/`. `tools/build_stairfan.py` builds the sheet.
