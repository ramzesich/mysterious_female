# The picture on deck 7's plaque wall (`slot_plaque`)

The user's watercolour of a reader (`reference/photos/portrait_drawing.heic`, git-ignored, never committed; "It is not a
certificate, as I planned"). Cut inside its paper (no tape, no room) to 3:4, sent at 432 x 576. PixelLab
`image_to_pixelart` at 168 x 224 (as La Cucina's), 1 generation each (2026-12-06):

| Try | Letter | Mode | Job id |
|---|---|---|---|
| `try1.png` | BL | redrawn, seed 7 | 27f32d9d-4670-4890-8cf5-f821237cff14 |
| `try2.png` | BM | redrawn, seed 21 | 13b4c72e-f711-4b89-82bd-846e1fd2f7b5 |
| `try3.png` | BN | faithful, strength 200, seed 7 | 9a9f4dd9-3086-4551-9313-b8f9d6338777 |
| `try4.png` | BO | faithful, strength 120, seed 7 | 262dd1a1-4d4e-40fb-a36b-a39e70b1b6ad |

`tries.png`: the four at 2x, side by side.

**On the wall** (2026-12-06, in place of the certificate, its size: 18 x 22 in the photo slots' gold frame, 24 x 28;
framed as `tools/frame_nook_thumb.py` frames them). PixelLab `image_to_pixelart` at 18 x 22, 1 generation each:

| Try | From | Mode | Job id | |
|---|---|---|---|---|
| `thumb1.png` | BO, cropped to 18:22 (`thumb-input.png`) | redrawn, seed 7 | 6e1a0fb5-19c0-4e27-89e4-b42c1a593bbc | hollow head |
| `thumb2.png` | the same | redrawn, seed 21 | 61244eb0-73d3-4114-9876-837e1b2dff9b | a blob |
| `thumb3.png` | the same | faithful, 150 | 3050103d-0745-4e71-b5b8-eeefcbf0e751 | stripes |
| `thumb4.png` | the painting, cropped to 18:22 | redrawn, seed 7 | 02e66717-65fd-4f6e-8568-3bac7ae22099 | hollow head |
| `thumb5.png` | the same | redrawn, seed 3 | 98b63d96-91bc-49ab-9500-06839d63c73e | BS |
| `thumb6.png` | BO shrunk by box, no generation | | | BT |

Shown on the wall: `docs/part-11-round-3/deck7/plaque_thumb.py`, `plaque-thumb.png`, `plaque-thumb-close.png`.
