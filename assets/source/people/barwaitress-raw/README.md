# The Sports Bar's waitress (deck 11, row 67, 2026-12-15)

11BZ, the referee: of two pro characters (64 px, side view, `style_character_id` the cabin maid's, 10 generations each) the user took **11CG**.

| Picture | Character | Used |
|---|---|---|
| `tries/a-*` (11CF, long trousers) | `4e20b6a7-3adf-4f47-98a8-4a80fd648faf` | no |
| `tries/b-*` (11CG, shorts, bright ginger hair) | `b789d32e-f6a2-444a-aa57-1bd0bc81d732` | **yes** |

**What she does, settled with the user (2026-12-15):**
- **The bar closed** (until region 8): on the floor between the crate by the big screen (207.83 m) and the counter forward of the beer tap (203.81 m), stacks of clean mugs from the
  one to the other, empty-handed back; her back to us at each stop, Bumbusik passing; walking she bounces her. One upturned stool goes aft of the tap (x 66 to 126 in `compose.py`).
- **The bar open:** behind the counter by the tap (px 136 of the room), serving; neither affects the other. The crate is gone then; the fans stay as they are.
- **The dash** (11CI, the whistle, taken back by the user: "Visually, the whistle makes little sense to be in her mouth all the time"): dashed through from the front she stops and looks
  back after Bumbusik, her mugs wobbling a little if she has them, then walks on; from behind no look, the mugs alone.
- **A tangerine, 11CM:** she stops it with her foot like a football and passes it back along the floor, mugs and all; Bumbusik can pass meanwhile and picks it up again.

`edit_image_pro_flash` (5 each): `carry-1` `bb312304-a642-4251-9f89-a576772aaf8d`, `carry-2` `c1a186e9-b97c-438e-aaa9-3107b8bb7dc0`, **`carry-3`** (11CQ, the user's, of 11CO to 11CQ)
`78ca7326-dab1-423c-a595-2476a8b8a8af`, **`polish`** `9943ff6e-5606-4c0b-bd8e-6b6bff617c8b`. `stills.py` finishes the standing pictures (`load`, `free`): the column four of one whole mug. The walks
and the kicks were made while she had a whistle between her lips; `clean.py` takes it out. `animate_image_pixminimax` (1 or 2 each), `clean.py` makes `clips/`:

| Clip | Job | Used |
|---|---|---|
| `walk-load1`, `walk-load2` | `02b7f5dd-b871-40cb-9ff8-88effb0ec935`, `f114d58a-4570-4e9d-8192-ef0a76f814db` | **1**, frames 1 to 12, 3 px a frame by her planted foot |
| `walk-free1`, `walk-free2` | `23f0e7b7-4ae7-4bdc-8177-cd79a1527f18`, `32e5be10-06db-4759-8fc7-674b0c45d25e` | **1**, the same, 3.1 px |
| `blow-load1`, `blow-free1` | `9fb8879a-f63e-4ffb-8e40-a347a842249b`, `9dd246d1-5450-4059-8eaf-95d105a4281d` | no: the whistle, her cheek swelled over her face |
| `blow-load2`, `blow-free2` | `41b4e92a-a379-4a26-92a7-ba27d5d9bf74`, `ae3d677c-a217-4dd5-8907-4774b8be7e08` | no more: the whistle, taken back |
| `look-load1`, `look-load2` | `276eb796-1c29-480a-a15c-99abb65d972a`, `ab71b1ca-f5b0-4759-adc3-ce5bc428edc7` | **1**, the mugs' wobble by rule (`SWAY`); the wobble alone is the still with it |
| `look-free1`, `look-free2` | `749ce1a5-e710-45cf-a8b9-fa5faa482bed`, `d0a20631-0c0a-4224-83d4-b01955f403ca` | **2** |
| `kick-load1`, `kick-load2` | `1a3732a2-6149-4f00-bdcc-5c0ec49be940`, `0faa795a-954b-4a28-9bc2-39aa2e6b4da8` | **2** (asked with a ball: her foot comes down on it) |
| `kick-free1`, `-2`, `-3` | `bb807ca0-266e-4f54-b4fa-720c0462c899`, `abc4baf9-f72e-493e-a66a-c0c9037b17be`, `f987ad47-b024-4f17-b66f-813e9e4ee188` | **2**, her foot 3 px lower on the game's fruit |
| `bar1`, `crate1` | `9abb9adb-1873-4d13-97a1-d042e6bc3939`, `41c1dca1-2e20-4fa5-93d8-c418b1b7a60b` | **bar1** at both stops; `crate1` no: an ungainly bend |
| `polish1` | `92d6dabc-486f-438d-9ae9-c8515cb7dcae` | **yes**, behind the counter |

The ball in the kicks: its middle 10 px ahead of x 48 with the mugs (x 58), 12 without (x 60), under her foot from frame 4 to 11, kicked at 12.

**Built and approved in play, 2026-12-15.** After `stills.py` and `clean.py`, `clips/` goes into `../barwaitress/` (`walk-mugs` as `walkmugs`, `look-mugs` `lookmugs`, `kick-mugs` `kickmugs`), `tries/free` as its `stand`, `in-north` `back`, `in-south`
`front`; then `tools/build_people.py`, `tools/build_heads.py`. `polish1` is read by `tools/build_sportsbar.py`.
