# The Sushi Bar's picture (`slot_sushi`; the secrets' refinement 26, 2026-12-06)

Bumbot behind a table, eyeing a packet of crab sticks on a plate (the user's photo, `reference/photos/Bumbot/crab_meat.heic`,
git-ignored, never committed). It was the Chapel's picture (`slot_chapel`, after the ceremony) until the user took it out
("I'm taking the photo out of here"); the user chose the photo first, then the place: the Sushi Bar's wall, deck 12,
180.04 m, right of the chef's counter, from the start. Sent whole at 432 x 576 (the user's "a"), the pack's printing left
as it comes (their "a").

| Try | Tool, size | Job id | |
|---|---|---|---|
| `try1.png` | `image_to_pixelart`, 168 x 224, seed 7 | 412eadb8-d57e-491a-b7d4-0064a98662d2 | a smile, yellow eyes, the pack a book |
| `try2.png` | the same, seed 21 | 8ad6610f-2445-440a-8025-8013ec767c3c | yellow eyes, the pack a book |
| `try3.png` | the same, faithful, strength 200 | 632a4d56-dab1-4333-93c3-099254855852 | photo-like |
| `try4.png` | `image_to_pixelart_pro_flash` (6 generations), its own size 79 x 116, the pack described | f5622391-213c-4aba-aa54-8b6684280802 | **used** |
| `try5.png` | `image_to_pixelart`, faithful, strength 100 | 3ac2a2ff-9ae0-4861-b033-4ed4be1a9d14 | photo-like |
| `try6.png` | the same, strength 140, seed 21 | 0cd282fe-2772-4741-8c69-01143f3e9a5a | photo-like |
| `thumb-s7.png` | try 4 redrawn small, 18 x 26, seed 7 | b0b30d4a-0057-486f-afef-b09109c783df | an orange ground |
| `thumb-s21.png` | the same, seed 21 | b11c5870-cfae-4184-81f2-8945a83d36e5 | muddy |

13 generations. The user: 1 and 2 "look bad", the photo-like ones not, "because none of our pictures are"; "4".

- `assets/ship/photos/slot_sushi.png` is try 4 as it came; E shows it at 3x in its gold frame (`library.panel`, the user's
  "3x" of 3x and 4x).
- **On the wall:** `thumb.png`, try 4 shrunk to 18 x 26 by each pixel's commonest colour (the user's third of three; as
  Bumbot in the cat photo), framed by `tools/frame_nook_thumb.py sushi` as `assets/ship/photos/thumb-slot_sushi.png`
  (24 x 32). It rests washed 12% toward the wall and pulses up to full colour (`PICTURE_REST` in src/highlight.js; the
  user: "Give it a small wash", 12 of 8, 12, 20).
