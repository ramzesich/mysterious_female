# The sea's surface (2026-12-10, the Refinement session)

The user's overhaul of the sea seen up close (overboard), then in the wide views. The game draws the sea by rule now
(`src/sea.js`, `Surface`); what it keeps from this folder is the blue by depth of try 5, worked out by
`tools/build_sea.py` into `assets/ship/sea/sea.json`.

## The stills: PixelLab `create_image_pro`, 344 x 192, opaque, 10 generations each

| Try | Job id | How |
|---|---|---|
| 1 | `11452543-6192-4fce-82f6-64f99f124c50` | "calm open sea ... mild small waves", the game's sky and far sea as the style, seed 11 |
| 2 | `581eb985-9796-4fca-87d4-358e00705640` | the same, seed 29 |
| 3 | `8a4c7356-8600-45d9-b408-0634bbd90057` | "short soft horizontal strokes and gentle swells", the style, seed 7 |
| 4 | `097c073e-fc28-48b4-b88f-456b059e380f` | the same without the style, seed 53 |
| 5 | `a28b503f-8ca9-48eb-8a21-45760c191145` | the old sea's 19 blues and white as the palette, "never in neat arcs", seed 101: **chosen** |
| 6 | `bd5549b3-2065-4958-9e23-cbc2d76dac09` | the same, seed 202 |
| 7 | `0b4006d3-fdd6-49b4-97cd-02bea91f1434` | the palette, the old sea as a reference for its tones only, seed 303 |
| 8 | `d64d4fcf-1666-443a-ac12-2b274c8b9fdf` | the same, seed 404 |

Tries 1 to 4: "I don't like any of those. It has to be close to the current one in terms of tones and color palette".
Try 5, its blotched top cleaned and made to tile (`tools/build_sea.py`), was approved as a still.

## Moving it: what was turned down

Every way of moving the still picture was turned down ("The motion looks awful"): scrolled aft in bands (the waves tore
across the bands), scrolled as one piece ("The entire strip moving slide by slide looks terrible"), its rows swayed,
colour cycling along its wave lines, and PixelLab loops of it (`animate_image_pixminimax`, 256 x 192 crops: `90fbcf70`,
`1586ba26`, `f28be781`, `c1be6592`; `animate_image`: `170221e6`; "Neither of them works"). 25 generations in all.

What the user chose, on the test page `tools/sea_lab.html` (live versions side by side at the game's size): **6** (small
crests drawn by rule, each growing, lifting, shrinking away and drifting aft), over **6b**'s water (try 5's blues by depth
laid in short streaks of the next blue: "the different color tones form stripes that contrast too much" in plain bands),
with **6d** (the far sea's band over the waterline streaked too); from afar **W1** (the same at a third of the size, the
horizon 6 blues darker); under the intro's sun **S2** (the crests lit, glints along the path; one glint taken out).
