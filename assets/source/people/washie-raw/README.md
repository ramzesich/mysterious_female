# Washie, the crewman with the sanitizer (deck 11, by the aft lifts; plan-the-rest §7g, 2026-12-14)

His uniform from the user's photo of the dining area (its clothes only, in words; the photo was not uploaded and nobody's face is his): a cream
short-sleeved shirt, small dark buttons, grey-brown trim on the sleeves, a small emblem on the chest, black trousers, a black half-apron. He keeps his own
colours (on the palette the cream shirt goes mint). Pro characters, 64 px, side view, the drill's officer as the style.

| Try | Character | |
|---|---|---|
| 11AR `tries/a` | 5d9b211b-5295-4734-96ef-4b21561cec40 (10) | not taken |
| 11AS `tries/b` | d5f1ad75-1844-4c28-b24f-87899068ea16 (10) | taken, "a bit slimmer (not slim ...)" |
| 11AT `tries/c` (its state Slimmer 1) | 0f60d27f-c0dd-444f-b166-0e9b561afbe5 (10) | **the user's**, with 11AS's blush |
| 11AU `tries/d` (its state Slimmer 2) | 8869fc62-edcd-4d67-82a6-3e8a5594b80c (10) | not taken |

`blush.py` lays 11AS's cheeks, pixel for pixel, on 11AT: `rotations/`, the pictures every clip of his starts from.

(11AV: from the front the blush is two pixels a cheek, never on the face's own darker edge; the user, 2026-12-14.)

| Clip (PixMiniMax, 96 px on green, pinned from its first picture back to it: `pins.py`, `fetch.py`) | Job (2 each) |
|---|---|
| `sing1` his loop, facing us | 278ebcc1-bf2e-44f0-ba86-f801a4c93cad |
| `squirt1` the arm out, two squeezes, side-on | 86c014a8-8efc-4a40-a63e-2df1847ded5e |
| `wiggle1` the duet | 1301e474-94f5-480a-9ac7-6a3c88b0b9f1 |
| `her-rub1` her hands held out, rubbed | d5835cae-1d23-48bc-b232-187014ad0d80 |
| `her-wiggle1` hers in the duet | 8d1b75d5-7025-46e8-81f1-2553e862dfd0 |

`cut.py <folder for the sheets to look at>` cuts them into `clips/` (strips of 96 px cells): the generator's strokes in the air off, his body in the squirt his
still's own, his blush laid back in every frame that faces us, his raised palm from one clean frame. Frame 15 of `wiggle` is not used (his hair falls).

| `wash2` a tangerine caught, squirted, polished, tossed (`wash1` not used); the fruit is the game's, at his palm of each frame (`PALM` in `washie_wash.py`) | 01d94e3f-3598-4937-a8e8-facf748d41b5, a55f9a3f-589b-4c84-92a9-e987a7f768ff |
