# The spa's salon and the man under the hood dryer (deck 11, 55 to 65 m; plan-the-rest row 70), 2026-12-15

He sleeps under the dryer with cucumber on his eyes; now and then he sneezes and the slices fly (the user's own, in place of the plan's guest feeling her way along).
Chosen: the man **11DJ** (`gen/sit-2.png`), the client **11DM** (`gen/station-2.png`), the manicure table **11DO** (`gen/nails-1.png`), everything at 12%, the dryer
and the table mirrored and a wallpaper stripe forward. Built by `tools/build_salon.py`, then `tools/build_ship_art.py`; played by `src/world/sneezer.js`.

| File | What |
|---|---|
| `dryer.py` | The rough of the new dryer with a sitter: the old piece turned, its hood lifted over her husband's approved sit (`rough.png`) |
| `station.py` | The rough of a dressing table with its lit mirror, 11DJ's own chair and sitter before it (`station.png`) |
| `dress.py` | The table cleaned by rule, the client and the empty chair cut off it (`still/table.png`, `client.png`, `chair.png`) |
| `nails.py` | The rough of the manicure table (`nails.png`) |
| `sets.py` | His set: 96 x 96 green, the dryer and the chair flat magenta; his eyes shut, the slice off by rule (`still/set-*.png`, `bare.png`, `furniture.png`) |
| `fetch.py`, `cut.py`, `frames.py` | The clips' jobs and download; he alone, the generator's white puffs out (`clips/`); the slice set on his eye and in his fingers in every frame |
| `place.py`, `salon.py`, `salon2.py`, `salon3.py` | The previews over the running game: the tries, the washes |
| `rough_film.py`, `mirror_film.py`, `film.py`, `pops.py` | The sneeze over the salon: the roughs, then with his own clips |

| What | Job |
|---|---|
| `gen/sit-1.png` (11DI), `sit-2.png` (**11DJ**), `sit-3.png` (11DK): `edit_image_pro_flash` of `rough.png`, seeds 1 to 3, 5 generations each | c480d9ce-9ebd-4043-8a0a-e55e8cc055c0, 179a78bc-cf3d-4121-8569-d6b94b3d68e9, a4a1a3a6-30aa-4e89-8b5b-dceb238dd809 |
| `gen/station-1.png` (11DL), `station-2.png` (**11DM**), `station-3.png` (11DN): the same of `station.png`, 6 each | 190e9b40-7a3e-412e-a6d5-3eaa3edc4793, d3b506af-011c-477a-b7c8-8475871d2f74, 9d3039f5-b174-4147-9620-8b495ab2ebf2 |
| `gen/empty-1.png`, `empty-2.png` (used): the client taken out of the first two, 6 each | 74847500-d15f-4e76-b78b-0d842c9afd31, 1dde91b1-0879-4573-9f81-b56d9a377c37 |
| `gen/nails-1.png` (**11DO**), `nails-2.png` (11DP): of `nails.png`, 5 each | baadddef-1941-4ec5-a353-4d3cf183005c, 6c5b830d-89ac-44fe-b743-e6bdf37569bf |
| `calm-1`, `sneeze-2`, `fresh-2` (used); `sneeze-1`, `fresh-1` not used: PixMiniMax, 2 each | in `fetch.py` |
