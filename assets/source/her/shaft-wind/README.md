# Her in the shaft's gusts, and with a spider in her hair

PixMiniMax on the crawl's green set (`../crawl-level/start.png`; `start-low.png`: the same with the shaft's ceiling drawn in).

| Folder | What | PixelLab |
|---|---|---|
| `brace-a/` | **Used**: braced in the gust (seed 5; 2 generations) | 6410dda5-6204-41d9-bd7c-b992bbad2d18 |
| `back-a/` | **Used**, its first frames: her start (seed 9; 2). The rest, a scramble backward, was the spider's hit until the user's "it gets tangled in her hair" | 1efe6027-0522-474c-8c74-1f5900e8dad7 |
| `tangle-a/` | **Used**: both hands in her hair, the spider stuck in it (seed 5; 2), from `tangle-in-5b.png` | bf5e7c9c-6fea-46ff-868f-8abb3009ec4b |
| `fright-a/`, `fright-b/` | Frights higher than the shaft's ceiling (2, 1): not used | ef34f489-a9a2-4ee7-ba20-e43eb98c3a2a, bce6dbe7-3ce6-4724-86ab-6c2fe99ca8f4 |
| `tangle-still-4.png` | A still of it (`edit_image_pro_flash`, seed 4; 5), too high: not used | 236cd5b2-5a36-437c-8f8e-1d2f32b442e3 |

`cut.py` cuts them out of the green into `brace/`, `back/`, `tangle/` in her crawl's colours; `tools/build_shaft.py` packs the frames
used (`HER_WIND`) into `assets/ship/shaft/her-shaft.png`, in her sheets' cells.
