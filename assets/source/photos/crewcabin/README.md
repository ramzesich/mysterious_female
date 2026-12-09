# Her crew cabin's picture (`pic_crewcabin`)

Bumbot lying on the sofa's arm by a bowl of cherries (the user's photo, `reference/photos/Bumbot/2026-07-17 17.19.17.heic`,
git-ignored, never committed). The picture over her bed in her crew cabin (deck 3) has been a small one of it since
2026-11-14 (`bumbot_picture()` in `tools/draw_rooms.py`, 48 x 24, `assets/source/rooms/bumbot-by-the-bowl.png`); the
user, 2026-12-09: "This we're turning into a picture as well. Not a secret": E there opens this one full screen, as the
other pictures do; the small one on the wall stays as drawn.

**Sent:** the photo at 576 x 432 with everything but him and the bowl blurred (the user: "we should blur everything but
him and the bowl"; then "milder, and also even milder around the edges", "It should start right at the edges of them and
slowly increase while we move outwards"): `blur.py`, its C1 (2 px at their edges to 7 at 180 px). The user had the photo
unblurred sent too, to compare; those three tries are not kept here (their home, sharp).

| Try | From | Tool | Job id | |
|---|---|---|---|---|
| `c1-redraw.png` | C1 | `image_to_pixelart`, 224 x 168, seed 7 | fb52d17b-467a-49fe-84c2-7170a8e5582e | eyes orange, the sofa brown |
| `c1-faithful.png` | C1 | the same, faithful, strength 120 | a0113a8b-af60-4a88-8360-d19f7db0ea9c | photo-like |
| `c1-proflash.png` | C1 | `image_to_pixelart_pro_flash` (6), its own size 117 x 85 | dbe63e39-1906-46dd-a86a-7480a609b199 | **used** (the user's 6: "6 is good, let's keep it. He lost half of his whiskers, though") |
| `c1-proflash-s7.png` | C1 | the same, seed 7, "long thin white whiskers on both sides" | 9e1643b0-a4b1-45ac-9cad-e3c66a6b7448 | no whiskers, pale eyes |
| `c1-proflash-s21.png` | C1 | the same, seed 21 | 637ba5c3-9b89-4590-a4df-35c5fbec6929 | no whiskers |

The unblurred photo's three (not kept): f54c65dc-2545-40a3-bb0a-1a5cf0c5ab1e, d27c732f-9d5f-4534-a579-212f0575eeab,
234571d6-f3bf-4f10-ad1f-1328fa23aa37. 28 generations in all.

**Its whiskers:** `whiskers.py` draws the three he lost on our left (the user's C of two: lines from his muzzle across his
cheek and on over the wall, as the photo has them; D, the right side's pixels mirrored, was the other) into
`assets/ship/photos/pic_crewcabin.png`. E shows it in the gold frame, at the size the panel gives it (4x).
