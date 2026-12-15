# The Great Outdoors' reader (deck 11, the table at 237 m; plan-the-rest row 71), begun 2026-12-15

The old lady who read there in a wicker chair of her own, drawn over the terrace's wooden one ("Now there are two chairs, one on top of the other"), made again in the
terrace's own patio chair: the same look (grey hair, light blue shirt, white trousers, brown shoes), a smaller head, a dark red book. The idea ("Yes"): now and then she closes
her book (the warning), pushes her chair back, stands and stretches in Bumbusik's way, then sits, pulls the chair in and reads on; run into while she is up, the bounce.

Chosen: **11CS** (`still/sitting.png`), and the umbrella over her table 28 px taller, **11CV** (its pole's plain row 35 repeated; the couple's at 241 m left as it is).

`rough.py` the husband's sit in that chair on green (`rough.png`, `bare.png`, `bare-arm.png`); `cut_still.py`, `clean.py` take her off the green and the furniture.

| What | Job (`edit_image_pro_flash`, 6 generations each) |
|---|---|
| `gen/sit-1..3.png`: the chair's arm 4 px off in the rough, a doubled leg. Not used | 6e4c96b7-7d30-4ac3-9c14-8a1ece43880e, 77185194-672b-472c-b619-fc3d324990a0, 23849b26-5d37-4861-881e-cb9f0ccc275f |
| `gen/sit-4.png` (11CR), `sit-5.png` (**11CS**), `sit-6.png` (11CT) | d76833a3-9806-43a5-9b50-d0f19b11793a, 624fbaab-2b41-4702-9f54-f8a756054d04, ed1915c4-dbf7-4b24-9934-cf5862de69f4 |

**The book became a tablet** (the user: the book "might imply that it can be collected by the player"), 11CZ, "A real cover" that she closes: `tablet.py` sets it px by px in the
approved still's hands (`still/tablet-B.png`). `sets.py` the flat set (132 x 104: the chair magenta, the table yellow), `fetch.py` the jobs of every clip, `cut.py` takes her off it into
`clips/<name>/` with the chair's place in each frame (`chair.json`).

| What | Job |
|---|---|
| `gen/sit-7.png`, `sit-8.png` (11CX), `sit-9.png`: the tablet's tries, seeds 1 to 3 | bf336fcb-82cd-4eed-a598-4a8eb4ed6476, c05103b3-db3b-4819-a062-9b4c653e5f3f, ce0704e4-dda4-48af-bcba-2295328549ca (6 each) |
| `gen/rise-f1`, `-f2`, `-w1`, `-w2`: with the book, on the flat set and on the wooden one. Not used | in `fetch.py` (PixMiniMax, 32 frames, 1 each) |
| `gen/tab-3`: the cover shut, the tablet laid down, the slide back, the rise, the stretch; `tab-1`, `tab-7` not used | in `fetch.py` (1 each) |
| `gen/tan-1.png` (used: her sit with the tangerine), `tan-2.png` | fb8aca4e-de00-4bf6-b6a4-516cd7abc07c, 5bb29685-fb18-40b4-b28e-dc1a74b0ab60 (6 each) |
| `gen/look-1`, `back-1` (looks after a dash), `drop-3` (startled into the chair; `drop-1` not used), `catch-1`, `bite-3`, `lower-1` (`catch-3`, `bite-1` not used) | in `fetch.py` (1 each) |

**The user's own touches:** `cover-by-hand.png`, six frames of the cover's closing (`cover_sheet.py` made the sheet; never written again by a tool; `byhand.py` reads it and takes the same
specks off the other frames by rule). `fruit.py` the starts with the game's own tangerine, `others.py` cuts the other clips, `sheet_view.py` a clip enlarged for checking.
