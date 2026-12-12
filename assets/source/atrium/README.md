# The atrium's walls (the user's visual overhaul of the atrium, 2026-12-12: "Let's start with the background")

From the user's photos of the atrium (`reference/photos/atrium_*.heic`, `round_stairs_central_area (1)/(2).heic`,
`deck_7_central_area (1)/(2).heic`; none of them was sent anywhere: the look is in the roughs and the words). What they
show: fat round burl columns with wide gold bands; white stepped ceilings and balcony fronts with a hidden warm light;
tall windows with grey-beige drapes on decks 6 and 7, the sea behind; burl panels with brass inlay; Guest Services'
dark fluted wall with a small light under each batten, a long pleated counter with a brass band and a black top, a lit
sign.

**What the user chose:** of three looks of the wall (A burl panels, B windows, C cream) B, "it is already a mix": windows
on decks 6 and 7, the cream wall on decks 8 to 10. Then: the first windows were too big ("Where did you see such big
windows?": wide panes, no crossbar, thin drapes; made again from the photos), "Let's not put windows on deck 5", "On
the deck 5 I want the Guest Services look more like on my photos", and of the whole in the running game: "I like how it
looks here", then "Approved".

## Pieces (PixelLab `edit_image_pro_flash` from flat roughs drawn by rule, `roughs.py`; every shape stays in place)

| File | What | Size | Generations | Job |
|---|---|---|---|---|
| `wall-cream.png` | Look C: the cream wall, its cornice, white band, dado, low panels, skirting, **and the column** | 240 x 128 | 9 | 175c7d1e-1a41-4cbd-81ca-27ecc4843716 |
| `windows.png` | The window bay as on the ship: three narrow panes, a crossbar, drapes and sheers, burl pilasters | 240 x 128 | 9 | dc6bf84c-6dbe-4965-aa84-8b40cea2465f |
| `guest-services-wall.png` | The fluted wall with its small lights and a wall screen | 208 x 128 | 6 | 51a50f7f-b979-4d1c-b238-5e4c64f1af90 |
| `guest-services-counter.png` | The counter with two monitors and a card holder, on green | 128 x 56 | 6 | 1cb547b7-f4e2-429a-8203-b0ae9829a285 |
| `tries/burl.png` | Look A, burl panels with brass inlay: not chosen (shown also for deck 5 and for deck 7's plaque walls) | 240 x 128 | 9 | e5e27dc9-06cf-429e-a640-677aac89f1ee |
| `tries/windows-first.png` | Look B's first windows, too big | 240 x 128 | 9 | 960908d2-60de-4ea7-ad6a-818b35f05c1e |

48 generations. `tools/build_atrium.py`'s `walls()` lays them by rule into `assets/ship/atrium/` (its docstring has
what each built picture is): the cream wall's large raised panels are taken out (the paintings of decks 8 to 10 hang
there), one cornice, band and skirting run along every deck, the windows are fitted between the columns' edges and the
lifts' pier, the columns are a picture of their own.

## How the game layers it (`buildAtrium` in `src/scenes/ShipScene.js`; checked from the decks round it, the promenade,
a balcony, the outside view, mid-climb, a lift's ride, the shaft's look down, the evening light)

- A deck's wall under everything on it (`DEPTH.decor - 0.5`).
- The live sea in the panes (`windowView`, `decor + 0.005`, over the decor: **a pane must never lie under a decor
  panel**, so deck 7's plaque walls are solid bays), the drapes, sheers, mullions and crossbar over it (`+ 0.007`).
- The columns over the walls, the windows and deck 7's plaque panels (`+ 0.02`; the aft panel reaches 7 px behind one),
  behind the receptionist (`+ 0.09`) and every prop (`+ 0.1`).
- Guest Services' counter a prop (`+ 0.1`), the receptionist behind it between a monitor and the card holder; its sign
  one of the ship's signs, the look `lit` (`src/signs.js`).

**Washed 12% toward the corridor wall** (the user, 2026-12-12, of 12%, 20% and 35% laid over them in the game: "Let's
do 12"; then the double staircase, of 8% and 12%: "12"): the columns, the burl pilasters between the windows (inside
`wall-6`, `wall-7`), the lifts' pier and the staircase's two pictures, by the builder (`WASH`, `washed()`); the walls,
the glass cars and the counter (already washed by deck 5's level) as they were.

Left as they were: the skylight (drawn by the game), the walks' railings and fronts, the floors, deck 7's plaque
panels, the game's cove light and downlights over decks 7 to 10. The pillars' places are the old ones (16 px nearer the
lifts aft than forward, so the windows by the lifts are cut a little differently fore and aft).
