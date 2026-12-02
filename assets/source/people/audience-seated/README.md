# The theatre's audience, all in the one seat (2026-11-19)

The user: the theatre's props "washed out too much", the half-turned seats out for "empty chairs like the one that the
guy sits on"; then "Make all of the people in the theatre sit on the same exact chair ... Fill much more chairs with
people, randomly. Make them slightly washed"; and "behind the right (closest to the screen) chair arm, but obscure the
left (far) part of the chair". All `edit_image_pro_flash`, 80 x 80 (the people sheet's cell, the game's size).

| File | What | PixelLab |
|---|---|---|
| `../../ship/theatre-seat-side/frame_0.png` (`edit-s4.png`) | The empty seat: aud_popcorn's game picture, him taken out | `7b4bf611-153f-4bef-ac24-635016b452a3` (5) |
| `cell-<name>.png` | The five named as the people sheet had them, each in his or her own chair | the sheet |
| `nochair-aud_popcorn.png` | Him without his chair, the same pose | `2f1a313c-4b2e-4916-84fb-5688d5533ba8` (5) |
| `nochair-aud_gent.png` | | `5f2a1141-db6f-41bd-924f-4c44ef17aceb` (5) |
| `nochair-aud_lady.png` | | `2b38b615-4bd3-46d4-bbd7-9ac27409668c` (5) |
| `nochair-aud_girl.png` | | `6cf5eeb3-0a25-415d-a5fe-c48088718d5e` (5) |
| `nochair-aud_granny.png` | | `5946211f-1702-4969-83ea-e827a7a3dbd4` (5) |
| `new-1.png` to `new-10.png` | Ten others from them, two each, the same pose: a girl with a soda, a bearded man, a man in a blazer, an older man in a cardigan, a blonde in red, a woman in purple, a boy with a toy car, a girl with a doll, an old man with a moustache, a woman in teal | `3bc140e3-b79c-4218-8453-8e379ad2c4c4`, `32ecffec-e937-4375-9aac-5ed2d62529a8`, `9618ded6-3ba5-431c-b244-cd20ce5d6bc6`, `6ef0e118-c00c-40e1-bf4c-1db9b38a035e`, `fc7fb1be-3b69-4c9c-9d1b-9a4a1e1a25ac`, `9841d601-637c-4908-924c-6a8c6f607127`, `931c7b95-456a-4bd0-8f07-de14f0ff98f3`, `b473b1d6-816a-420c-a8d0-791bf6affae6`, `be94e344-3a7c-4571-ab1a-906108f55aa3`, `e83ebd28-56c4-44d5-a81d-0f4254defc90` (5 each) |
| `compose.py` | The seat split at row 60 (the backrest and far arm behind, the near arm's pad, the seat's front and legs in front), each sitter between | |

The five named stay people (`tools/cast.py`, `wash` 0.12; their PixelLab pictures kept as `stand-own-chair.png`, and kept
from `tools/fetch_people.py`); the ten are ship pieces `audience-0` to `audience-9` (`assets/source/ship/audience/`),
with the empty seat, each with a lightly washed `-lt` twin; `tools/build_ship_map.py` fills about half the empty seats,
the same each build, none beside the balcony's lighting booth door. 80 generations.

## Eight more (2026-12-02)

The user: "we will need more diversity. Meaning, adding more seaters and also shuffling them better"; asked who: "A broad
mix"; shown, "Approved, yes, both" (deck 6's floor and deck 7's balcony). Each `edit_image_pro_flash` of one of the five
named without a chair, "a different person in exactly the same sitting pose", 5 generations; into
`assets/source/ship/audience/frame_10` to `frame_17` by `compose.py`.

| File | Who | From | PixelLab |
|---|---|---|---|
| `new-11.png` | a man in his thirties, glasses, a green polo | aud_gent | `63b6a246-96c9-4cdc-ba0a-d3d3954700db` |
| `new-12.png` | an old man, white beard, tweed and a flat cap | aud_gent | `1f62ffdf-49f4-4ace-a86b-1cc82f9108c2` |
| `new-13.png` | a woman with a grey bob, a navy cardigan | aud_lady | `b7c3c364-da74-42f2-acbc-7947e70a8f8f` |
| `new-14.png` | a young woman with braids, an orange dress | aud_lady | `030d75c2-4cae-45bd-846f-cc14a4d81ccc` |
| `new-15.png` | a teenage girl, a ponytail, a yellow t-shirt | aud_lady | `381be0fc-cfab-47b5-8376-baf1f78de90a` |
| `new-16.png` | a teenage boy, a grey hoodie | aud_popcorn | `89ad41fc-b78b-4c4e-9111-71ad945d7ae8` |
| `new-17.png` | an elderly woman, silver hair, glasses, mint green | aud_granny | `19946a77-4ae9-4bee-a065-8fd2353c95be` |
| `new-18.png` | a young man with a beard, a red checked shirt | aud_popcorn | `4228a8e2-d103-4985-83ad-f2c8a71e624b` |
| `tries/new-15-teddy.png`, `new-16-teddy.png` | the two teenagers first made from aud_girl: a child's size and her teddy bear (unused) | aud_girl | `12c89231-…`, `3009c3f8-…` |

The seats (`tools/build_ship_map.py`, `seat`): the eighteen dealt like a shuffled deck, each seated once before anyone
repeats, about 70% of the free seats (was 55%, ten people); the seats at the theatre usher's second stop (218.95, 219.9 m)
never empty. 50 generations.
