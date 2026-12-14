# The guest locked out on his balcony (`balcony_guest`, deck 10 aft)

The Refinement session, 2026-12-14: 10BD, "make him read as locked out" (the user, of the old one: "What is this? I have no clue of either
him or what's needed here"). The same man (character `6771ef05-487c-4392-bafa-95fa964dc005`), now in his own colours. Built and approved in
play. 49 generations, his door's 24 among them.

| Picture | Job | How | Used |
|---|---|---|---|
| `tries/tug-1` | `c5181235-e5b9-4ae2-836e-5e3e7b4c4e44` | `edit_image_pro_flash` of his stand with a white bar before him (`stand-handle`), seed 1, 5 | the tug's pose |
| `tries/knock-1` | `914aa5ca-78e8-42f8-853c-8cc000badfe2` | edit of `back-80`, seed 2, 5; its knocking marks taken out | the knock's pose |
| `tries/inside-1` | `e4c6c4a5-ba7b-4af4-9a01-537703c4e6ae` | edit of `front-80`, seed 3, 5; the marks out (`inside-clean`) | seen from inside |
| `tries/tug-loop-1` | `f79858b4-ac7b-4fe2-aebb-6da43792fad9` | PixMiniMax `set-tug` to itself, 12, 1: his fists went 10 px with his body | no |
| `tries/tug-loop-2` | `da4512c4-5d45-4da3-af4b-2ff5162bf1e0` | with a green pole to hold, 12, 1: he carries the pole off | no |
| `tries/tug-loop-3` | `fad34f13-eae5-4112-847c-fc7bc95d7e9a` | the same, "short hard jerks", 8, 1: the pole and his feet stay | **approved** |
| `tries/grip-1` | `d22a2aa0-702a-46bc-9dbd-361feca2b7e6` | PixMiniMax `set-stand` to `set-tug`, 8, 1 (without 3 and 4) | **approved** |
| `tries/toknock-1` | `95adcf18-9e8c-43dd-88f6-679c8968a534` | `set-tug` to `set-knock`, 8, 1: from the handle's other side | no |
| `tries/turn-aft-1` | `9a3a1dbd-f061-454b-822a-dbf7cc187e9f` | `set-tug-aft` to `set-knock`, 8, 1 | **approved** |
| `tries/rap-1` | `3d6cd745-11b3-4a6b-b0d2-7f446e343050` | `set-knock` to itself, 8, 1 | **approved** |
| `tries/inside-rap-1` | `736ee045-0444-436f-9b7d-dc7f9f5e6435` | `inside-clean` to itself, 8, 1 | **approved** |
| `tries/walk-1`, `idle-1` | `6c321376-4ea3-48f6-be03-1cba9ca3780a`, `c9ba3c55-dc14-40c3-b4d8-f0ae8ff43150` | from `set-bookless` (`grip-1/3`) to itself, 12 and 4, 1 each: the old two were another drawing of him | in the cabin |

`wave`, `thanks`, `stand`, `back`, `front` are his old ones. `fetch.py` downloads a job, `clean.py` makes `clips/` (the pole out; the tug
and the grip mirrored about the handle, the user: "He should stand facing left, on the other side of the door handle"), `setup.py` writes
his people folder and `assets/ship/guest/`.

**His door** (10BG; "there's no door, just windows"): `assets/source/balconies/tries/unit-shut-2` (`a5b69a23-8cc9-406c-aeb8-d175f7de2c7b`, 6),
`unit-open-1` (`0a65cbc8-7e16-466a-89ba-5f2661c822be`, 6), made its twins by `clean_shut.py`; `unit-shut-1` (10BF, the sliding glass shut,
`44047af1-9717-45c3-9e90-f2a0ef609d30`, 6) not taken. From inside: `assets/source/ship/redeco/guest10-door/out-1` (`cb92ac10-c613-4978-ae88-b05515d2e444`, 6),
laid by `guest_door` in `tools/draw_rooms.py`.

The films shown: `docs/part-11-round-3/deck10/guest/film.py`.
