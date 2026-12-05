# Her bend to the telescope's eyepiece (`scope-look`, 2026-12-05)

On the funnel's top, standing 24 px forward of the telescope's post (`SCOPE.stand`), she bends to its eyepiece and
holds it with her near hand; played back reversed to straighten up (`her-scope-up`).

- `make_start.py`: the game's own picture of the spot with the new telescope (BOX (212, 52, 340, 180)), turned green
  with its lightness kept (`set-green.png`), and her sheet's standing frame laid whole over it at the cell (7, 29)
  (`start-green.png`; cut from a diff, the railing in front of her would have cut her into strips).
- `raw/s3/` (`8bb8e352-404c-409a-9e8f-73aa422d48db`, **used**) and `raw/s7/`
  (`0db9b221-fb0d-4618-82d2-21eb4e68e33e`: her colours shift from frame 5): PixMiniMax, 8 frames, 1 generation each.
- `cut.py s3` → `cut/s3/` (by colour: green 12 over red and blue; her largest piece; pinholes filled), and
  `cut.east('s3')` → `east/` (her 84 px cells, feet on the bottom row), which `tools/build_sprites.py` reads.

Checked frame by frame: her feet on the floor row in all nine, her eye at the eyepiece and her near hand on the tube's
end from frame 3, no generator copy of the tube left in her; frames 4 to 8 are the hold.
