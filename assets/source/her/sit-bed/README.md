# Her sit on cabin 8206's bed at the ending (the user, 2026-12-05)

She squats where she stands on the bed and swings her near leg over its side, where it hangs straight down. Built into
her sheet as `sit-bed` (`tools/build_sprites.py`), played by the home scene (`src/world/finale.js`, `BED_SIT`).

1. `make_start.py`: the game's own room picture cut to 128 x 128 (`set.png`), a green copy (`set-green.png`), her
   standing frame where the scene has her (`start.png`, `start-green.png`).
2. The end pose: `edit_image_pro_flash` of `start.png` (6 generations each), `tries/end-e867469d.png` (seed 11, used) and
   `tries/end-c0fc8510.png` (seed 27). `cut_end.py` cuts her out by what differs from the room, clears the picture's frame
   the edit redrew, shortens the shin by six rows (the user: "her leg has to stay proportional"), makes it 1 px thinner
   (the user), and moves her 11 px aft so that she sits where she squats (`end-cut.png`, `end-green.png`).
3. The clip: `animate_image_pixminimax` from `start-green.png` to `end-green.png`, 16 frames, 2 generations each:
   - `raw/b5`: job `edd530d2-555f-487d-899e-73afaba41eb0`, seed 5: **used**.
   - `raw/b8`: job `c4469d54-6f40-45e5-be88-f6197a24ae41`, seed 8 (her arms thrown out straight for a frame).
   - Toward the first end pose (11 px forward): `raw/s5` `5512c2af-44ce-4a19-bfb2-bba04037dfea` (it slid her along the bed),
     `raw/s11` `25cda55f-178a-4f3b-b2e1-27086dbbc3d5` (a hop through the air), `raw/s27`
     `ce0c7602-5f9e-4045-8b8b-6792af0fb26f` (its backgrounds cycled colours).
   The prompt (b5, b8): "Slowly and calmly, keeping both feet planted on the bed the whole time, she bends her knees and
   squats straight down in place until her bottom rests on the bed's front edge; only then she slides her near leg
   forward over the edge so the lower leg hangs straight down in front of the bed's side, and puts her hands in her lap.
   She never leaves the bed, no hop. The bed and room stay still."
4. `cut.py <try>`: her out of the green by colour (`cut/<try>/`). `mend.py`: the frames used, strays cleared by rule, the
   last frame the approved pose; `clip/` as in the room, `east/` her sheet's sources (84 x 84, facing east, the hanging
   foot on the bottom row, her standing feet 12 rows up).

`review.py` measures a try (her head's middle, her bottom's back edge, the seat's row) and draws it on the room.
