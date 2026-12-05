# Deck 11's giant chess pieces

The secrets' refinement 14 (the user, 2026-12-05: "Remove all the chess pieces, and let's generate 6 chess pieces, 3 whites
and 3 blacks. We'll place them on rows 1, 2, 3, 5, 7, 8"; whites on 1, 2, 3, blacks on 5, 7, 8, the user's pick). One row
of six generated at the game's size, cut piece by piece by `tools/build_chess.py` into `assets/ship/chess/`, in its own
colours.

`create_image_pro_flash`, 128 x 40, no background, no style image, 6 generations each (24 in all):

| Try | Seed | Job | |
|---|---|---|---|
| `tries/row1.png` | 1 | `25c981b7-b496-4f5e-a80c-9740b9726c2a` | **chosen** (the user, "1") |
| `tries/row2.png` | 2 | `19eddabd-bc07-44c3-8d69-892ba43623fb` | |
| `tries/row3.png` | 3 | `6d36ba7f-a934-47be-893a-0293813c9b50` | |
| `tries/row4.png` | 4 | `211c5ffc-a68c-4400-8106-3ea233d27a50` | |

The prompt: "Six giant garden chess pieces standing in one row on a flat floor line, evenly spaced with a gap between each,
not touching. Strict side view, completely flat front elevation, no perspective, no depth. From left to right: white rook,
white knight (its horse head facing right), white king (tallest, a cross on top), black pawn (shortest), black queen (a
crown on top), black rook. Knee-high outdoor plastic chess pieces for a cruise ship's pool deck: glossy white ones with
light grey shading, glossy black ones with dark grey highlights, round bases. Clean pixel art, 1 px dark outline, simple
shading lit from the upper left. All six bases on the same bottom row. Transparent background."

Checked: six pieces, each one piece of pixels with no specks, all on one bottom row; 14 to 17 px wide (a square is 20),
the king 36 px tall (her 59).
