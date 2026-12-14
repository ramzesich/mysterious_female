# The mojito's tray (deck 11's bar to deck 12's old lady)

The user, 2026-12-14: "We need to generate a proper tray for the mojito" (it was the one drawn in code, 26 x 4, still the lunch's). Inpainted into the
vase's stand as the vase's own tray was (`../tray-vase/`, its `set.png`), `inpaint_image_pro_flash`, mask x 18, y 33, 28 x 7, 5 generations each; the
jobs in `fetch.py`, the trays cut by what differs from the set (`tries/`), brought to one glass by `size.py` (`sized/`: six columns out of the plain
middle). Shown in her hands in the game (`docs/part-11-round-3/deck11/tray-looks.png`):

| Try | Letter | |
|---|---|---|
| 1 | **11Z, chosen** | round, dark wood, a brass rim (22 x 7; the glass stands on its row 3, `TRAY_LIP` in `src/world/carry.js`) |
| 2 | 11AA | silver |
| 3 | 11AB | bamboo, a handle at each end |
| 4 | 11AC | turquoise enamel |

Into `assets/ship/oldlady/tray.png` (`tools/build_oldlady.py`), loaded as the texture `tray-mojito`.
