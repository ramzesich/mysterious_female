# Her grip on a lone post (2026-12-03)

The grip socks climb the same everywhere (the user: "The socks mechanic should be the same everywhere—the way it is
explained on the tooltip"; the wall jump removed). Up the Great Outdoors' sun cover's two posts (226 and 233 m): her
step in and her grip on the post, then the balconies' climb frames from the floor, then a hop onto the canvas with her
own jump's frames (`tryPost` in `src/world/balcony.js`).

- `base-226.png`, `base-226.json`: the game's own picture round the 226 m post, her hidden (the renderer's snapshot,
  halved), and where the view stood.
- `sets.py` -> `sets/ground.png`, `start.png`, `end.png`: 128 x 128, turned green as the balconies' sets are, the post
  at column 64, the floor at row 120; her socks stand 11 px forward of the post (from `assets/sprites/her-socks.png`)
  and the balconies' perch figure (`assets/source/balconies/sets/perch.png`) on the floor, centred on the post.
- `cut.py`: her frames cut out of the green (green leading the other channels by over 40 is the set's), her largest
  piece kept.
- `tries/start-1/`: used, frames 1 to 8 (`cut-01` to `cut-08`), packed by `tools/build_balconies.py` as the clip `post`.
- `tries/start-2/`: not used (her hands up beside her head like ears in frames 4 and 5).

| What | Tool | Job | Generations |
|---|---|---|---|
| The grip, try 1 (used) | `animate_image_pixminimax`, 8 frames, both ends pinned | `37c6c4ae-388f-4d6a-b886-ab55a4a49668` | 1 |
| The grip, try 2, seed 7 | `animate_image_pixminimax` | `9318c851-ef19-4bd1-b2cb-7cd4fbfdd05a` | 1 |
