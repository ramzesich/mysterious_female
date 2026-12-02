# The lighting catwalk's railing seen close: "ФСБ ПАСУТ СУКИ!" (`sec_engraving`)

The user, 2026-12-02, of the photo slot on the catwalk's wall: "why would there be a picture on the wall ... That's a
walkway above the stage ... Instead of a picture (remove that frame) we'll do another secret. Remember that photo about
ФСБ? That's what will be engraved on the far end of the railing there." Their photo: `reference/photos/painting_2.heic`
(git-ignored; its pixel art is kept in `assets/source/photos/balcony/rail-try1.png`).

- `rough.png`: the catwalk's railing laid out flat by rule at close-up scale (256 x 128) in the room's own rail colours:
  the handrail, the lower rail, the end post with its cap, the dark behind.
- Redrawn by `edit_image_pro_flash` ("keeping every shape exactly where it is ... worn brushed grey steel ... No text"),
  9 generations each: `r1.png` seed 7, job c6849739-3047-4587-9c0f-0a85d19d8676; `r2.png` seed 21, job
  40860f7b-1911-4d8a-b6c3-75367a639978: **used** (the user's "Take 2").
- `scratch.py` scratches the words in by hand, one line, centred on the handrail and 3 px over its middle ("Move the
  phrase more to the center, and make it a bit bigger"; "a single line"; "Move the phrase up a few pixels"): each letter
  on a 6 x 9 grid scaled by its strokes to 8 x 12, a dark groove with a lit pixel under it, the baseline wavering a px.
  `python assets/source/closeups/engraving/scratch.py` writes `assets/ship/engraving-fsb.png`, shown by E at 3x with no
  frame.

In the game the railing ends where the scratch is ("if the railing ends on the close up ..., it should also end in the
game"): `rail_end` in `tools/draw_rooms.py`.
