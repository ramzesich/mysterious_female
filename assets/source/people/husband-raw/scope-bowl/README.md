# Her husband at the soft-serve machine, seen through the telescope (2026-12-05)

The user: "He is holding a relatively big bowl, and is overfilling it. Then, takes a scoop, eats, smiles and leaves."
Made on the game's own shot of the Great Outdoors' machine (`machine-bare.png`, the camera at 10641, 396).

| File | What | PixelLab | Generations |
|---|---|---|---|
| `start.png` | His side view (`../../../hud/husband/short/east.png`) on 96 px | | |
| `tries/a1.png`, `a7.png` | Holding a big white bowl at his waist (a1 **used**) | edit `f2672c86-b7ca-4f00-af67-94739800a8aa`, `8e0b68e3-0cb9-4336-81ce-619d0782d0c6` | 10 |
| `make_set.py` | The shot cut to 128 px, green (`set-green.png`), a1 mirrored at the counter's aft end (`start-green.png`) | | |
| `tries/b1.png`, `b7.png` | The bowl lowered under the nozzle (b7 **used**) | edit `2f7cacd4-9bd1-4c00-b94d-2e1099865732`, `35ea7757-6626-4875-a4fc-5f8b5b4c3997` | 12 |
| `tries/c1.png`, `c7.png` | The bowl overfilled (c1 **used**) | edit `61bf7587-b512-4b7c-a033-861267fdb431`, `d17bcfbf-01b7-433e-9e05-db730a624f33` | 12 |
| `raw/e3/`, `raw/e7/` | From c1: the bowl to his chest, a spoonful, chewing, the smile (e7 **used**; e3's set changed colour) | PixMiniMax `242b97ec-3336-4a7d-b194-b7b7604a7b8f`, `19272986-47f9-4f78-85cc-c2b71c5ca798` | 4 |
| `raw/w3/`, `raw/w7/` | A stride on the spot with the bowl, from e7's last frame turned aft, pinned to it (w3 **used**) | PixMiniMax `23a158eb-099f-4f17-9b99-4e7b46bc2331`, `f20c5516-ff8d-4353-b1ef-2f7e35ea8115` | 2 |
| `tries/r1.png`, `r7.png`, `h1.png`, `h7.png` | A red bowl, then overfilled: begun without asking, stopped by the user ("I liked the first animation"); **not used** | edit `c9cfb581-…`, `95442205-…`, `902410c1-…`, `ab58b319-…`; two PixMiniMax jobs stopped (`699eb2b5-…`, `f1936407-…`) | 30 |

The pipeline, in order:

1. `cut.py e7`: his frames off the green (green 12 over red and blue; his largest piece; no hole filled, or the set's
   green stays in him).
2. `mend.py`: rows 105 and down (his legs, planted) from the first frame in every frame: the generator redrew the
   checks each frame.
3. `bowl.py`: the bowl darker (the user: "little visual distinction between the bowl and the ice cream"): in each
   frame what is under the white shape's narrowing is the bowl, its light px at half their tone; the drips under it
   out ("no need for them"). Also the walk (on its floor row).
4. `fill.py`: the filling by rule, from b7's empty bowl to c1's heap, row by row from the bowl up (10 frames, the last
   the eat clip's first).
5. `at-machine-by-hand.png`: **the user's file, never written by a tool**: the 26 cells (the filling's 10, the eating's
   16) at 37 x 63, magenta empty, as the user touched them up in Paint. `byhand.py` reads it back to `clip/machine/`.
6. `shave.py`: the moustache out of the smiling frames (the eating's last two, the whole walk), the nose's underside
   kept (the user: "He still has to have his nose on those frames").
7. `export.py`: `bowl-fill`, `bowl-eat`, `bowl-walk` into `assets/source/people/husband/`; then `tools/build_people.py`.

His hair came out lighter than his own through the edits (#623E30 against #422E21); a darkening was made and dropped
by the user's choice: the GIF approved as it was.
