# Her burnt gag at the Great Outdoors' coffee station (scenario 34; 2026-12-06)

The user: past the meter's orange "she drops the cup, it shatters, she is burnt gag, respawn"; the gag agreed: the coffee
over the rim onto her hands, she jerks back, the cup falls and breaks, she shakes her hand and blows on her fingers.

`make_start.py` takes the game's own frame of the moment (the renderer's snapshot halved): she crouched under the left
urn's tap facing east, the user's cup at her fists, and the same frame without her; she and the cup cut out
by what differs (her outline filled), on a green copy of the spot (`set-green.png`, `start-green.png`; `start.png` on the
real spot; `place.json`: the 128 x 128 box, the floor on row 112, her middle on column 64).

| Folder | What | PixelLab | Gens | |
|---|---|---|---|---|
| `raw/s11/` | PixMiniMax from `start-green.png`, 16 frames, not pinned, seed 11: the coffee runs over and down, she flinches, the cup falls and breaks, she stands, shakes her hand, blows on her fingers. The ground came back teal | `979afeae-02ee-4946-8beb-f712fca70392` | 2 | **used** |
| `raw/s27/` | the same, seed 27: the spill red on the floor (it read as blood), a red drop from her mouth, the cup lying whole | `562ee577-540c-4737-84c1-54d878471935` | 2 | |

In all, 4 generations. `cut.py` makes `clip/0..16`: frame 0 her exact frame in the game (`start.png`'s pixels, so the gag
hands over pixel for pixel), then s11's 16; the teal ground out by colour; the coffee, orange, turned brown by its
lightness; standing, the clip's figure was 63 px to her 59 with a skirt to her calves: rows cut from her skirt's plain
middle until she is 59; her shoes on the floor row in every frame; the puddle (dropped by the generator after its 5th
frame) carried on under the cup's pieces. `preview/`, `preview.gif`, `preview-sheet.png`: over the game's picture of the
spot. Approved ("Yes"), then built by `tools/build_coffee_burn.py` into `assets/ship/coffee-burn.png` + `.json` (her
head per frame for the popups, her hand per frame for the smoke). In the game, the smoke off her hand drawn by rule (the
user: "Add a little bit of smoke when she burns herself"; `coffeePuff` in src/world/coffee.js); approved.
