# The kids' pool's mushroom without its water (deck 12, 2026-12-05)

The user: "Now, the mushroom. Let's clean everything that's hanging from it, that looks weird"; of the two, "2".

- `before.png`: the finished piece as the atlas had it (`mushroom-fountain`, 58 x 62, after the shrink and the palette).
- `dry.py` → `by-rule.png`: every water pixel out (blue, cyan, teal), the colour beside it where one lay inside the
  cap's underside, what is no longer joined to the mushroom gone. Its underside stayed patchy (water had been drawn
  into it).
- `tries/redraw-1.png` (`c64d2fb5-23ab-46a6-af30-18d457f42900`, from `before.png`), `tries/redraw-2.png`
  (`de70e93f-a555-41e4-baaa-a0533e378a1f`, from `by-rule.png`, **used**): `edit_image_pro_flash`, the pictures padded
  1 px each side and 2 px on top to 60 x 64 (5 generations each).
- `mushroom-fountain.png`: `by-rule.png` with rows 17 to 28 (the cap's underside) from redraw 2, cut back to 58 x 62.
  `tools/build_ship_art.py` uses it in place of the piece (`picture`), before the palette.
