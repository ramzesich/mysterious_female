# The atrium's staircase and its two glass lifts (the user's stairs overhaul, 2026-12-11)

The ship's own layout, from the user's photos (`reference/photos/atrium_from_above.heic`, `round_stairs_central_area
(1)/(2).heic`, `reference/web/atrium/NorAtl-43900-*.jpg`): a double staircase, decks 5 to 6 only. One foot in front of
two glass lifts (two base steps between two brass newels, the handrail's curl on each), two arms that sweep out across
the tubes' fronts and turn away round their sides to deck 6, the inner rail unbroken from arm to arm. The lifts serve
decks 6 to 10 (no deck 5 landing, the user's word). The game's old flights 6-7, 7-8, 8-9 go.

**Nothing here is built into the game yet.** The picture approved by the user is `preview/approved-2026-12-11.png`
(`preview/compose.py` lays the pieces into the game's own picture of decks 5 and 6: `d5-*.png`, `d6-*.png`, shot with a
marker at the staircase's depth, `two.json` their cameras; it reads the pieces from `art/` beside it, so copy them
there or change its paths before running it again).

## Geometry (world px; the atrium's middle CX 4904, deck 5's floor 1424, deck 6's 1280)

Worked out as a plan (x along the deck, z away from us) and shown from the front. An arm is an arc round (CX +- 30, 0):
inner rail radius 46, walking line 73, outer rail 100; sweep 120 degrees; 16 steps of 8 px from the landing (16 px up,
two base steps) to deck 6. Screen x = CX +- (30 + r sin a), height by the angle. The lifts' centres CX +- 38, a tube's
radius 36, the pier's half width 80. Handrail 30 px over the treads (her waist; the user: "As in my photos").

## Pieces (PixelLab `edit_image_pro_flash` from flat roughs drawn by rule, 6 generations each, the car 5)

| File | What | Job |
|---|---|---|
| `front-t11.png` | The right arm's near side, on green, 144 x 192 (the floor line its bottom edge, world x from CX): the cream band, the brass balustrade, the handrail, the newel. **The user's choice, A** | 212b9036-3166-4462-9ca8-3d3206cc44db |
| `back-t21.png` | The right arm's steps and inner rail, on green, the same canvas | 85720980-4494-47dd-886d-ed368a949753 |
| `pier-upper-32.png` | One deck of the lifts' pier, 160 x 144: burl wood, two black channels. It repeats by the deck | fce57ead-b4d0-473e-8726-1a3ced586eec |
| `car-33.png` | A glass car on green, 64 x 96, its floor at row 87 | 7b36ece3-79bb-49df-b684-7751ee7035aa |
| `tries/front-r12.png` | Balustrade B (with a crop of the user's photo as the look): turned down | c1ba89aa-e900-40c5-bdf9-03ec5c43544e |
| `tries/back-r22.png`, `tries/back2-t21.png` | Other tries of the steps, unused | b8d92336-..., bce6b291-... |
| `tries/pier-lower-31.png` | The pier with glass tubes: they came as steel pipes, unused | bc568cbd-4067-4fa9-8be3-3d361b5660d9 |

The left half is the mirror of the right. `roughs_stairs.py` and `roughs_lifts.py` draw the roughs.

## What the build must do to the pieces (all in `preview/compose.py`)

- Green out, and a fringe pixel's green taken down to its other colours (`key`).
- The two base steps are laid from the steps picture's own treads (my rough had hidden the lower one).
- **The inner rail past the tube's side is behind the tubes** (the user: "should not be visible. They are behind the
  tubes"): what the steps layer has over the pier's width (canvas x 0 to 79) above world y 1279 is taken out; the top
  tread runs to the pier's edge (the user: "Fill the circled gap. On both sides").
- **On deck 6 the top tread's face is 2 px, not 4** (the user: "the green strip should be shorter (in height) at least two
  times"): its lit top row and one row of its carpet, over the walk's floor line.
- The car: a notch of green inside its outline mended, its panes (not its corner posts) see-through.
- The glass tubes on deck 5 are a tint and chrome rings drawn by rule.

47 generations for the picture; her four climbing clips are in `assets/source/her/stairs/` (15 more), played over this
picture by `preview/anim.py` (`preview/climb-in-place.gif`). Picture and clips approved by the user, 2026-12-11.
