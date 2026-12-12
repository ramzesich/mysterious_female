# The tea's tray (delivery 2)

The user, 2026-12-12 ("Let's generate a normally-looking tray for the tea"; "A" of two): the tea's tray drawn in code (22 x 3,
`tray-22` in `src/world/carry.js`) replaced by a generated one, inpainted into the game's own picture of the tea's low table
by deck 10's forward lobby door (113.2 m; `set.png`, 64 x 64, the renderer's picture at game px, the tray and the pot hidden,
the table's top at row 31; `set-with.png` as it was), with `inpaint_image_pro_flash`, mask x 16, y 23, 32 x 8, 5 generations
each:

| Try | Job | Seed | |
|---|---|---|---|
| 1 | `f0419134-6945-4319-8407-d00322f9fb03` | 1 | **chosen (A)**: silver, a darker rim, small looped handles |
| 2 | `170f78be-1083-4e6d-89ee-92c0bbbfc7c1` | 2 | silver, a pale top, round loops (B) |
| 3 | `83cd1b8c-5e70-49c8-8d9f-b1f5f3633062` | 3 | dark wood asked for: nothing drawn |

`tray-try1.png` (28 x 5): try 1's px that differ from `set.png` by 40 or more (the generator's faint wall round it left out).
Rows 0 and 1 its handles, row 2 its rim, where the pot stands (`TRAY_LIP` 2 in `src/world/carry.js`; on the table as the old
bar's pot did, 26 px up); into `assets/ship/tray-tea.png`, loaded as the texture `tray-22`. The guest of 10230's take clips
have it laid in by `assets/source/people/guest10230-raw/tries/take/lay_load.py`, `lay_load_l.py` (their `load.png`).
