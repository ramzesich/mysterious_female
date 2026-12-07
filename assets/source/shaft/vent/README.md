# The shaft's fan

The user, 2026-12-07: "It is in the shaft, vertical, covered by its grille, rotating fast when there is a gust, rotating slow when
there isn't. Just extend the shaft a bit to the left to make place for the vent".

| File | What | PixelLab |
|---|---|---|
| `roughs.py`, `rough-turned.png`, `rough-edge.png` | The fan drawn flat into the game's own picture of the shaft's end, a little turned to us and strictly edge on (its blades could not be seen going round) | |
| `tries/turned-3.png` | **Used** (`edit_image_pro_flash`, seed 3; 6 generations): the metre of duct and the fan's ring | 65745a4a-ac6c-43a8-92d6-57961085008d |
| `tries/edge-3.png` | Edge on (seed 3; 6): not used | 0624b242-7c18-48de-b4f4-c99dfb863104 |
| `fan.py`, `fan-slow-*.png`, `fan-fast-*.png` | The blades by rule at each angle on the ring's oval, the grille's wires over them | |

Laid into the strip and packed (`fan.png`) by `tools/build_shaft.py`. `roughs.py` reads the strip as it was before the fan.
