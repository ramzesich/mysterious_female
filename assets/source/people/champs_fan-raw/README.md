# Champs' fan with the foam finger (12AF; the user, 2026-12-18)

She watches the match on the bar's screen; at each goal she leaps round into Bumbusik's way. In the game: `src/world/fan.js`, `FAN` in the config, `haz_fan_12`; the person `champs_fan`, in her
own colours. Made from the approved pictures of `../champs_b` (the fan who stood there as a still), set on a 96 x 112 canvas, feet's lowest row 104 (`sets.py`). 5 generations of the day's and 14 cents of credits.

| Clip | PixelLab job | How |
|---|---|---|
| `cheer.png`, the pose | `6df18a30-9feb-4c78-b214-e4b09009e348` (`tries/cheer-1.png`; try 2 `60597790-b8b3-493e-a204-43d0d7247e77`) | an edit of her front view, both arms up |
| `watch` | `c7444f75-0628-46ed-a8d1-f55cd458b330` | PixMiniMax on green, her back view to itself, 16 frames |
| `leap` | `11f8d4e2-5216-4a42-8e75-7e6b7521a8e1` | her back view to the pose, 16 |
| `cheer` | `b4214f83-86fe-4c6f-917d-c259feb6d78a` | the pose to itself, 12 |
| `turn` | `1c3de14d-efc1-44c4-94e3-c0e6bdd03ddb` (raw `back`) | the pose to her back view, 12 |
| `pointr`, `pointl` | `9a321a83-9994-4c09-a7ee-efb1e155962b`, `65ee4773-505c-493f-a339-42e072fe236f` (raw `slowpoint-*`) | the pose to itself, 16, "in slow motion, evenly ... every position of the arm in between is seen" |
| `batr`, `batl` | `43d53be8-1dfc-4fdc-b002-9fe44da68b3d`, `886ed637-82b2-4d23-8e2f-7a9465f9bd33` (raw `slowbat-*`) | the same, the arm swung low |
| not used | `d2c23510`, `0bf7948d` (raw `point-*`), `724a67b7`, `fa895e43` (raw `bat-*`) | quick takes: the arm jumped or smeared |

- `clips.py` picks the frames, sets them on her own colours (`colours.py`) and her shouting face where she faces us (`face.py`: the generated mouth's black top row read as a moustache).
- `fetch.py <name> <job> <n>` downloads a clip. After a change: `clips.py`, `to_sheet.py`, then `tools/build_people.py`, `tools/build_heads.py`.
- The leap's frames stand on the floor in the sheet; each one's rise over it is `FAN.rise`.
