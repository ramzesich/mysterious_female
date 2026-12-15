# The slippers under the two bathrobes by the sauna (deck 11, 47.2 and 53.6 m; the user, 2026-12-15: "The slippers are too tiny, let's regenerate (and replace all of those)")

The old pair (the sheet `props-6`) was 5 x 5 px. The user's: **11EB**, side on, in a line: 18 x 7 px, a slipper 12 px long (her shoe 9). Own colours, washed 20% as the spa is.
`rough.py` (the pair at its true size), then `make.py` (the tries to `tries/eb.png`, `ec.png`, `ed.png`); `frame_0.png` is `eb.png`. 5 generations each, 30 in all.

| Try | Job | |
|---|---|---|
| `side-1` | 7d77ab09-e61a-459a-82ff-eacbbadff64a | `create_image_pro_flash` with the robe's cloth (`style-robe-16`) as the style: muddled |
| `front-1` | 1279915c-8333-40b3-b739-e858cac6b9a9 | the same, from the front: did not read |
| `lean-1` | f4598123-f146-4d1b-9cc8-88b68832d51d | the same, stood on their heels |
| `side-2` | edf2a5e7-caa7-4483-853d-fc759b5fc917 | `edit_image_pro_flash` of the rough (32 px the least it takes: `rough-side-32`): **used**; 11EC is it with one a step ahead |
| `side-3` | f89002a4-db08-4696-b180-ad6566f3c25b | the same, another seed |
| `lean-2` | a6d86734-0188-4e04-92b1-e7b66a1e4baf | `edit_image_pro_flash` of `lean-1`: 11ED, not used |
