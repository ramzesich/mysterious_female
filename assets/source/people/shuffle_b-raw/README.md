# The shuffleboard's lady with a cue (deck 12, 54; the user, 2026-12-17)

PixelLab, 6 generations. `stand96.png`: her standing picture on 96 x 96.
- `cue3.png`: `edit_image_pro_flash`, seed 3 (5), `87a05b05-1f2c-4ae6-b0d3-a5c44d62ba7c`: leaning, a cue in both hands, its head on the floor.
- `push5/`: `animate_image_pixminimax` from `cue3-set.png` (on magenta, 112 x 96), 8 frames, seed 5 (1), `4f273e29-d13f-4add-ae2f-b13f4547d069`: the lunge (the generator changed the ground to green in most frames). Frames 0 to 5 used, backwards to come up again.

`tools/build_shuffle.py` cuts them to `assets/ship/shuffle.png` + `.json`, in her own colours, and draws the disc (`shuffle-disc.png`, 9 x 4).
