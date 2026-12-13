# Deck 10's man photographing the dome (`domeman`)

The Refinement session's deck 10, the user, 2026-12-13 (`docs/part-11-round-3-log.md`, deck 10's section): 10AE he leans back
and shuffles backwards with his camera up at the dome, 10AJ the long lens; the same man as before (hat, beard, jacket,
backpack), "In the other frames his camera should look like the one in 10AJ". Every picture and clip approved. 63
generations. In his own colours: on the palette his brown jacket went red in patches. `old/` is his folder as it was
(character `7a956cd3-6357-4fa6-a319-020144870524`); his back (`old/back.png`, a load near) is still that one.

Every picture on one 80 x 80 canvas (`tries/stand-80.png`, his old stand padded: 8 px either side, 14 over him).

| Picture | Job | How | Used |
|---|---|---|---|
| `tries/lean-1` | `857eec68-c99a-4ed4-9b3c-83fa01a7317c` | `edit_image_pro_flash` of `stand-80`, seed 1 | no |
| `tries/lean-2` | `ea6ea6ac-f4ab-44ad-8000-b42148b45dc8` | the same, seed 2 | **yes: 10AJ** |
| `tries/lean-3`, `lean-4` | `a5adb8fb-0f12-410f-a0d1-376fa09d7a90`, `ee391ae7-a8a1-4cb8-ab37-efd7671cc6d0` | `lean-2` with a short camera (3 was 10AI) | no |
| `tries/hold-1` to `hold-6` | `6679aafa-...`, `ffaa6493-...`, `6d72c30b-...`, `8e9feff1-...`, `05628940-...`, `e08927ba-...` | his hand out with the camera on his chest, as edits: another camera each time, or taller | no (the clip `lower-2` gave it) |
| `tries/shuffle-1`, `-2`, `-3` | `742982f6-bfb7-4f48-ae52-6bd44054f0d3`, `5ea7ea3d-90c1-4077-b1c9-103b3ea718e8`, `c4f10485-e749-4ecd-8b45-68620cb98a3e` | PixMiniMax, `lean-2` pinned to itself, 8 frames, seeds 11, 12, 13 | **2, played backwards** (asked to go backwards it walked forwards; the other way round that is a walk backwards to the px) |
| `tries/lower-1`, `-2` | `5de577b6-b720-4055-bf2c-8170ea8dc1c9`, `a6ebc8d6-f41d-40c9-b635-fc4ca7b42f9d` | PixMiniMax from `lean-2`, no end, 12 frames, seeds 21, 22: the camera down on its strap, then his other hand out | **2** |
| `tries/walk-1` | `02654ccb-6f94-4665-b371-492af2ec24d6` | PixMiniMax, `lower-2/6` pinned to itself, 8 frames, seed 31; 3 px a frame by the planted foot | **yes** |
| `tries/topple-1` to `-5` | `67384544-...`, `e5bd0ea0-...`, `847ef99a-...`, `bdd50980-858e-4a9f-b256-4e89198b1ad6` (4), `b45f2162-...` | PixMiniMax, `lean-2` pinned to itself, 12 frames, seeds 41 to 45: a third arm and his feet in the air; a lean forward; red patches on his chest (3, 5) | **4** |
| `tries/bite-1` | `ddebe84a-1346-4a66-adf7-96db1918f754` | PixMiniMax, `lower-2/12` pinned to itself, 8 frames, seed 51; at his mouth 2 to 5 | **yes** |

(`ffb7b1b6-7a2c-4b88-99d2-2314b782fc39`, one generation, was sent by mistake with a placeholder text.)

**What worked:** a thing that must stay the same from pose to pose is carried by a clip from the approved picture
(`lower-2`), not drawn again in an edit of another pose.

`setup.py` writes his folder `../domeman/`; then `python tools/build_people.py` and `python tools/build_heads.py`. His
hand in each frame of his eating (`FISTS.domeman` in `src/world/people.js`) from its own skin pixels. In the game:
`src/world/domeman.js`, `DOMEMAN` in `src/config.js`, `haz_domeman_10` in `tools/population.py`.
