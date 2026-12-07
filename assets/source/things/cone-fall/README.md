# The ice cream cone's fall at the soft serve machine (the user, 2026-12-07: "fix how the ice-cream cone falls on the ground")

Held into the red, the cone topples: the swirl leans away from her and pulls the cone over, it lands ice cream first, spreads
out and settles with the cone sticking up; the gull pulls the cone out, the splat stays a moment.

- `start.png`, `end.png`: the cone as the machine's is drawn when full, and the splat, at the game's px on green, the floor's
  first row 56, the cone's middle column 38.
- `raw/`: take b, used (PixMiniMax, start to end, 16 frames, seed 27, job `c3936917-1ee2-476b-9466-f6425d3083a0`).
  `tries/`: take a (12 frames, seed 11, job `aefe9fd4-e775-4fcf-90a0-6e07f4e820b8`; no landing in it). 4 generations.
- `tools/build_cone_fall.py` mends the frames (the bar drawn on the floor, stray pixels, the outline closed) and builds
  `assets/ship/cone-fall.png` + `.json` and `assets/ship/cone-wafer.png`.
