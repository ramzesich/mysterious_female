# The funnel's telescope (2026-12-05, the secrets' refinement 9)

The user: "the telescope should be directed out and down in the general direction of the great outdoors. If needed,
generate that too"; of the tries, "Try 2. It should be placed behind the railings".

- `spot-bare.png`, `spot-her.png`: the game's own picture of the spot by the aft rail.
- `rough.py` → `rough.png`, `set.png`: a flat rough of a telescope on its post, the tube at 25 degrees aft and down, its
  eyepiece 44 px over the floor, laid in the picture (BOX (212, 52, 340, 180), the floor at row 112).
- `tries/t5.png` (`41a0d19e-d8fb-4649-bf17-367174b306ca`), `tries/t11.png` (`924df27e-5dbe-4d59-ba98-3162965944a1`,
  **used**, the user's "2"): redraws of the rough in place (6 generations each).
- `cut.py` → `telescope.png` (34 x 49): cut from t11 by what differs from the place (threshold 40), holes of 3 px or less
  filled. `tools/build_funnel_top.py` copies it to `assets/ship/funnel-top/` with its post's column (14), its
  eyepiece and its foot. Drawn behind the railing (`D.exterior + 0.08`).
