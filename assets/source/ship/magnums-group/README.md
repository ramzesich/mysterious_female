# Magnum's club chair and marble table, made again (row 32 made over, 2026-12-06)

The user: sitters facing us in the club chairs by the round tables; "We can regenerate the tables, the chairs". The
old pieces (`old-leather-club-chair.png` 30 x 27, `old-marble-table.png` 28 x 20, `old-deco-lamp.png` 22 x 28) cut from
`assets/ship/ship.json` were too small for a seated adult facing us. `create_image_pro_flash`, 48 x 48, the old piece as
the style image, 5 generations each:

| File | What | PixelLab |
|---|---|---|
| `tries/chair-a.png` | club chair, a buttoned seat (seed 11) | `2f80e8e9-c917-4d09-932c-f9d317f9c76b` |
| `tries/chair-b.png` | **chosen (B)**: plainer, 40 x 36 (seed 27) | `529fbb31-c83b-4aad-a6bc-703e33f15fda` |
| `tries/table-a.png` | marble table, a broad foot (seed 11) | `b3a5d3a4-b2a3-4e1b-b5f2-c6275f8bcf1a` |
| `tries/table-b.png` | **chosen (B)**: a slim foot, 29 x 35 (seed 27) | `fd82a707-6936-4bd9-b237-ec293ba7299f` |

Approved with (the user): the old brass lamp kept, "Move it to stand in the middle of the table's surface" (its foot's
lowest row on the table top's row 4 of 1 to 5; its top 58 px over the floor), and the two paintings over the tables hung
8 px higher (60 px) so the shades clear them. Laid as `around()` lays them (a chair each side, the second mirrored).
In the atlas as `club-armchair` and `cocktail-table` (2026-12-07), in their own colours. Previews: `docs/part-11-round-3/deck7/r32_tries.py`, `r32_lamp.py`.
