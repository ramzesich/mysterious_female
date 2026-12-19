"""Builds the ship's art atlas (assets/ship/ship.png + .json, Phaser's JSON-hash atlas format) from
the raw PixelLab frames kept in assets/source/ship/ (GAME_DESIGN.md §2.1, §5.3).

Every piece is snapped to Resurrect 64. Doors are fitted to her scale (§5.4) by repeating plain
rows and dropping plain columns, so nothing is resampled. Every piece also gets a muted twin,
"<name>-bg", faded toward the corridor wall, for the background layer: props behind the action
never read as interactive (§2.1). The muted twins are not snapped back to the palette: the nearest
palette colour to a faded terracotta is a salmon pink, so they keep their faded hue instead.

Sources (PixelLab 1-direction objects, sidescroller view, Resurrect 64 palette, 2026-11-02):
    doors-1/   object d9b861cb-8039-4298-8c0f-7a1fc4c43861, 16 doors, 85px canvas
    props-1/   object 54a30b88-6f96-4b26-9999-a023a0f2a8e2, 64 props, 32px canvas
    props-2/   object 96d63a62-142f-4bd2-bc2b-22f1232daf2f, 64 props, 32px canvas
    props-3/   object a7fdf27e-6193-4767-a661-0a25d536c3df, 64 props, 32px canvas: restaurants,
               café, lobby (2026-11-03, for deck 5)
    props-4/   object 88f0ed0d-37b0-407f-ab67-523f0d24288a, 64 props, 32px canvas: bar, library,
               photo studio, shops, nightclub, theatre (2026-11-03, for deck 6)
    tall-1/    object 084f5932-777f-4804-93b7-6773efa99d7c, 16 tall pieces, 64px canvas (deck 6)
    theatre-seat/  map object a388646f-b80d-403a-87ab-4446106a66dc, 48px (try-2 kept, unused; half-turned,
               out of the theatre since 2026-11-19)
    theatre-seat-side/  the empty seat the stalls' people sit in, side-on: `edit_image_pro_flash` of
               aud_popcorn's game picture, him taken out (7b4bf611-153f-4bef-ac24-635016b452a3, seed 4, 5)
    props-5/   object f8f4f1fa-4267-48b8-b9e6-725209ad5a70, 64 props, 32px canvas: plaques,
               paintings, bar, casino, shop, kids' club (2026-11-03, for deck 7)
    tall-2/    object 310360e6-4a51-4387-ab44-88d5cbecbeed, 16 tall pieces, 64px canvas (deck 7)
    casino/    map objects: roulette 4c864558-dfe5-47cc-b1df-eb529f809ceb, blackjack
               aa1f888b-8206-42fc-88f3-5c50eb6adcad: three-quarter views, replaced; casino-2/ and
               balcony-rail/ hold four more table tries and two balcony tries, unused
    casino-drawn/  drawn by tools/draw_casino.py in strict side view: the roulette and blackjack
               tables, the Stardust balcony's front
    bridge-1/  object 1db4def9-4b46-4b61-8aa1-cc309ed5fed0, 16 bridge pieces, 64px canvas (deck 10,
               2026-11-06), shrunk to her scale ("height")
    tall-3/    object 4aa9472f-752f-47c8-888f-fb21a2d41c18, 16 spa, salon and gym pieces, 64px canvas
               (deck 11, 2026-11-06)
    tall-4/    object 38f8dc2d-2715-4873-bc7d-e22ba5a3f60e, 16 pool deck, buffet and outdoor café
               pieces, 64px canvas (deck 11), the soft serve ice cream machine among them
    props-6/   object b0dbbf7a-10f0-4ee7-90c7-0a1f72a006c0, 64 props, 32px canvas: spa, gym, pool,
               buffet (deck 11)
    sauna/     map objects: try 1 c5ad8bd8-a350-4b8e-9635-eaa6b10ab2db (three-quarter view, unused),
               try 2 b6055af6-53c6-4648-9c06-a87129189bae (flat side view): both unused, an outdoor cabin
               (the user: the sauna is built into the spa; drawn by the game instead)
    tall-5/    object bad65107-81b0-46cc-83a0-9bd72cf5f983, 16 sports, sports bar, kids' pool and
               lounge pieces, 64px canvas (deck 12, 2026-11-07)
    tall-6/    object a2f3d441-ee4b-4d22-beb9-27ea4a50efef, 16 restaurant pieces: steakhouse, sushi,
               teppanyaki, bistro, cantina, 64px canvas (deck 12)
    props-7/   object 3ddc73b3-825a-4e68-8a89-02182e1df110, 64 props, 32px canvas: restaurants,
               sports, kids' pool, chapel (deck 12)

Run from the repo root:  python tools/build_ship_art.py
"""

import json
from pathlib import Path

from PIL import Image

from palettize import palettize
from wash_levels import KEEP as WASH_KEEP

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "ship"
OUT = ROOT / "assets" / "ship"

CABIN_WOOD = (0xCD, 0x68, 0x3D)       # the plain cabin door's terracotta
WALL = (0xE9, 0xDF, 0xCC)             # the corridor wall that muted pieces fade toward
MUTE = 0.35
# A lighter wash, "<name>-lt", for the theatre's stage and seats (the user, 2026-11-19: "They are washed out too
# much ... let's wash out them only slightly"): only the pieces in LIGHT get one.
MUTE_LIGHT = 0.12
# And "<name>-w20", 20%, for every piece: the user's levels place by place, 2026-11-20 (`tools/wash_levels.py`,
# which picks among "-bg", "-w20" and "-lt" for each prop the map and the world place). Since then every piece
# has its "-lt" too; LIGHT is the list of those placed at 12% before it.
MUTE_W20 = 0.20
# Colours changed after the palette, name -> {from: to}: the towel swan's orange beak, impossible in a
# folded towel, whitened (the user, 2026-11-20; as the towel stack's swan's was).
# A piece's washed twins (-bg, -w20, -lt) darkened, every colour times this (their own hues kept; the palette's darker
# greys came out purple): the sun deck's lounger, "a bit darker" (the user, 2026-11-21).
SHADE = {"sunlounger-long": 0.7}
# Pieces kept off the palette (on it Champs' brown leather went a grey mauve, and lighter a pink), and pieces made
# lighter before their twins, every colour times this (the sofa: "make it lighter", the user, 2026-11-21).
# The Garden Cafe's buffet (the user, 2026-12-14; `tools/build_cafe.py`, `cafe-stalls/README.md`): its five stalls, tray stand, lattice screen, its chair and
# table in profile, in their own colours as they were approved.
CAFE = ("cafe-stall-salad", "cafe-stall-pasta", "cafe-stall-bakery", "cafe-stall-desserts", "cafe-stall-juices", "cafe-trays", "cafe-screen", "cafe-chair-side",
        "cafe-table-side")
OWN = {"door-restroom", "sofa-champs", "patio-chair", "patio-table", "patio-chair-arm", "grand-piano"} | set(CAFE)  # (the patio set: on the palette its teak went olive, 2026-11-22)
BRIGHTEN = {"sofa-champs": 1.9}
RECOLOUR = {"towel-swan": {"fb6b1d": "ffffff", "f79617": "ffffff", "cd683d": "c7dcd0", "9e4539": "9babb2"}}
# The theatre's seated people (`assets/source/ship/audience/`): ten, and eight more since 2026-12-02 (the user: "more
# diversity").
AUDIENCE_N = 18
LIGHT = {"theatre-seat-side", "drum-kit", "mic-stand", "guitar", "grand-piano", "speaker-stack", "basketball"} | {f"audience-{k}" for k in range(AUDIENCE_N)}
# The fitness centre's machines too (the user, 2026-11-20: "too washed out ... only slightly washed out, like
# in the theater").
LIGHT |= {"treadmill", "exercise-bike", "cross-trainer", "rowing-machine", "weight-bench", "dumbbell-rack"}
# And the spa's aerobics studio beside it (the user, 2026-11-20).
LIGHT |= {"yoga-rack", "gym-bottle", "yoga-mat", "medicine-ball", "dumbbells", "kettlebell", "water-dispenser"}
# And Entourage, the teen club on deck 7 (the user, 2026-11-20: "too washed out").
LIGHT |= {"tv-console", "foosball", "air-hockey", "dartboard-2", "arcade-cabinet", "vending-machine", "wall-tv",
          "beanbag-orange", "beanbag-blue", "monstera"}

# name: (sheet, frame, fit, options). fit is (width, height) for doors, or None to keep the drawn
# size. Options: "fill", the door's body was drawn transparent and is filled with the cabin door's
# wood; "lever", the row of a closed door's lever in the source, so every handle on board ends up
# at the same height (LEVER pixels above the floor); "height", shrink the piece to this many px tall
# (box-resampled, then snapped back to the palette), when the sheet drew it too big for her;
# "from_x", drop the frame's columns left of this (a neighbour's end drawn into it); "join", the
# columns (from, to) of the next frame to add on the right, where the sheet drew one piece across two.
# "level", for an open door drawn with its leaf swung toward us (see `level_frame`). "reframe", for
# an open door that must stand in its closed twin's frame (see `reframe`).
DOOR = (28, 74)                        # sized to her, like every door on board (§5.4)
LEVER = 36                             # about half the door's height, as on a real door
PIECES = {
    "door-cabin": ("doors-1", 1, DOOR, {"lever": 37}),
    "door-cabin-stickers-1": ("doors-1", 3, DOOR, {"fill": True, "lever": 36}),
    "door-cabin-stickers-2": ("doors-1", 12, DOOR, {"lever": 36}),
    "door-cabin-stickers-3": ("doors-1", 14, DOOR, {"fill": True, "lever": 36}),
    # (The sheet drew it in a dark frame, narrower than the closed cabin door's: `reframe`.)
    "door-cabin-ajar": ("doors-1", 5, DOOR, {"reframe": {"of": "door-cabin", "opening": (5, 5, 28, 72), "inner": (5, 5, 24, 72),
                                                         "wider": (9, 10, 24, 24)}}),
    "door-crew": ("doors-1", 6, DOOR, {"lever": 37}),
    # (Its frame came lower and wider than the closed door's, and 3 px off the floor: `level`.)
    "door-crew-ajar": ("doors-1", 7, DOOR, {"level": {"frame": (2, 70), "cut": (6, 7, 8, 9), "more": (9, 27, 31, 50, 58)}}),
    "door-crew-exit": ("doors-1", 13, None, {}),
    "door-deck": ("doors-1", 8, DOOR, {"lever": 35}),
    "door-deck-open": ("doors-1", 15, DOOR, {}),
    "door-watertight": ("doors-1", 11, None, {}),
}
PROPS = [
    "club-chair-side", "club-chair", "bar-stool", "lounge-chair", "side-table", "life-ring",
    "life-ring-rail", "railing", "extinguisher", "picture-sea", "picture-ship", "picture-art",
    "sconce-round", "downlight", "exit-sign", "assembly-sign", "hose-cabinet", "telephone",
    "plant", "sunlounger", "outdoor-table", None, "ship-model", "towel-trolley", "service-cart",
    "bin", "deck-chair", None, "hard-hat", "tub-chair", "table-lamp", "sticker-palm",
    "porthole", "gauge", None, None, None, "bell", "liferaft", None, None, "towel-shelf",
    "towel-table", "wall-sconce", None, "axe-cabinet", "minibar", "safe", "luggage-rack",
    "life-jacket", "coat-stand", "binoculars", "first-aid", "desk", "chair", "clock", "dresser",
    "bedside-lamp", "notice-board", "wet-floor", "telegraph", "globe", None, "bed",
]
for i, name in enumerate(PROPS):
    if name:
        PIECES[name] = ("props-1", i, None, {})
# The second sheet: the side-view life ring for overboard (§5.6), and small pieces asked for with it.
PROPS_2 = {
    0: "life-ring-side", 1: "life-ring-side-2", 4: "fish-plate", 5: "fish-tray", 6: "pool-ladder",
    7: "pool-towels", 8: "drinks-tray", 9: "plates", 10: "bollard", 11: "cleat", 12: "ice-cream",
    13: "ice-cream-cup", 14: "towel-swan", 15: "rubber-duck", 17: "anchor", 19: "deck-chair-2",
    20: "sunlounger-2", 23: "key-card", 24: "captain-hat", 25: "sailor-cap", 28: "compass",
    30: "lantern", 34: "sunglasses", 36: "beach-ball", 37: "cocktail", 42: "cake", 43: "coffee",
    45: "suitcase", 46: "duffel-bag", 47: "map", 55: "bar-stool-2", 60: "trophy", 61: "dartboard",
    62: "poker", 63: "ship-cake",
}
for i, name in PROPS_2.items():
    PIECES[name] = ("props-2", i, None, {})
# The third sheet: deck 5's restaurants, the atrium café, Guest Services (the user's photos).
PROPS_3 = [
    "table-dinner", "table-flowers", "table-long", "dining-chair", "dark-chair", "dark-table-lamp",
    "cafe-table", "cafe-chair", "counter", "desk-screen", "brochure-stand", "menu-lectern", "easel-sign",
    "rope-barrier", "service-station", "dessert-trolley", "wine-trolley", "palm", "orchid",
    "espresso-machine", "pastry-case", "banquette", "armchair-cream", "bar-cart", "poster-beach",
    "poster-fjord", "poster-city", "world-map", "wall-clock", "sconce-cream", "chandelier",
    "lamp-pleated", "floor-lamp", "screen-divider", "high-chair", "breadsticks", "oil-vinegar",
    "wine-glasses", "candle", "rose-vase", "wine-bottle", "luggage-trolley", "suitcases",
    "info-screen", "info-kiosk", "water-dispenser", "sanitizer", "wet-floor-sign", "urn", "bust",
    "olive-tree", "wine-barrel", "painting-ship", "mirror-gilt", "music-stand", "sideboard",
    "ice-swan", "cake-stand", "coffee-tray", "fruit-bowl", "plate-stack", "flower-vase",
    "umbrella-stand", "counter-bell",
]
for i, name in enumerate(PROPS_3):
    PIECES[name] = ("props-3", i, None, {})
# The fourth sheet and the first tall one: deck 6 (the user's photos and NCL's plan). The
# front-facing armchairs and theatre seats are left out (the game sees things from the side).
PROPS_4 = [
    None, None, "bar-table", "green-lamp", "tan-bar-stool", "beer-taps", "whisky", "cocktail-glass",
    "brass-ceiling-lamp", "nautical-chart", "ships-wheel", "telescope", "captain-portrait",
    "ship-in-bottle", "ships-bell", "camera-tripod", "softbox", "photo-couple", "photo-sunset",
    "photo-family", "reading-chair", "reading-table", "book-stack", "bankers-lamp", "magazine-rack",
    "chess-table", "computer-desk", "office-chair", "printer", "jewellery-counter", "perfume-stand",
    "sunglasses-stand", "handbag-shelf", "tshirt-rack", "souvenir-shelf", "till", "shopping-bag",
    "watch-case", "teddy-sailor", "dj-decks", "disco-ball", "velvet-armchair", "cocktail-table",
    "speaker-stand", "velvet-stool", "neon-bar", None, "mic-stand", "guitar", "bass-guitar",
    "keyboard", "spotlight", "amplifier", "snare-drum", "red-rope", "podium", "leaflet-stand",
    "popcorn", "champagne-bucket", "teal-bar-chair", "brass-lantern", "world-map-small", "fern",
    "plaque-stand",
]
for i, name in enumerate(PROPS_4):
    if name:
        PIECES[name] = ("props-4", i, None, {})
TALL_1 = [
    "bookcase", "ship-cabinet", "back-bar", "chesterfield-sofa", "mannequin", "grand-piano",
    "drum-kit", None, "photo-backdrop", "shop-shelves", "dress-rack", "dj-booth", "velvet-sofa",
    "bar-counter", "speaker-stack", "palm-tall",
]
for i, name in enumerate(TALL_1):
    if name:
        PIECES[name] = ("tall-1", i, None, {})
PIECES["theatre-seat"] = ("theatre-seat", 0, None, {})
# The restrooms' door by the Chapel (deck 12; the user, 2026-11-24, "generate a proper door for the restrooms"): try 2 of
# three, redrawn from the cabin door's own picture (its size and frame), a pale oak leaf with a pull handle and a kick
# plate; its sign's man and woman drawn by hand (generated, they were a smudge). In its own colours (`door-restroom/`).
PIECES["door-restroom"] = ("door-restroom", 0, None, {})
# Deck 12's sun deck lounger (the user, 2026-11-21): a generated piece at its own size (`sunlounger-long/README.md`).
PIECES["sunlounger-long"] = ("sunlounger-long", 0, None, {})
# Champs Bar's sofa (deck 12, in the aft high table's place; his handheld, 15, on it): try 3 of four at its own size,
# in its own brown made lighter (`OWN`, `BRIGHTEN`: the user's 4 of four, 2026-11-21; `sofa-champs/README.md`).
PIECES["sofa-champs"] = ("sofa-champs", 0, None, {})
# Champs Bar's counter, bigger (the user: "the bar prop itself must be larger", its right end where it was), after the
# real Champs Bar's honey teak front: try 3 of the second four, at its own size (`champs-bar-long/README.md`).
PIECES["champs-bar-long"] = ("champs-bar-long", 0, None, {})
# The Spinnaker Lounge's bandstand corner (deck 12): a guitar on its stand by a small amp, generated together (try 4 of
# four, at its own size; `bandstand/README.md`); his guitar pick (16) on the amp (the user, 2026-11-21).
PIECES["bandstand"] = ("bandstand", 0, None, {})
# (The empty seat and the ten people in it keep their 80 px canvas, `whole`: the seat at the same spot in each,
# where the audience's people sit in theirs; `audience/`: edits of the five into ten others, 2026-11-19.)
PIECES["theatre-seat-side"] = ("theatre-seat-side", 0, None, {"whole": (18, 62)})
for _k in range(AUDIENCE_N):
    PIECES[f"audience-{_k}"] = ("audience", _k, None, {"whole": (18, 62)})
# Deck 7's sheets (NCL's plan and the user's photos). Left out: the sheet's casino tables (no felt,
# no wheel), a famous portrait, a garbled "welcome" sign.
PROPS_5 = [
    "plaque-shield", "plaque-medallion", "certificate", "plaque-lighthouse", "plaque-crown",
    "plaque-red", "painting-harbour", "welcome-card", "painting-abstract", None, "painting-sea",
    "painting-flowers", "painting-blue", "bronze-sculpture", "gallery-bench", "track-spot",
    "champagne", "champagne-flutes", "decanter", "deco-lamp", "leather-club-chair", "marble-table",
    "chrome-stool", "cigar-box", "chips", "dice", "cards", "casino-stool", "chip-rack",
    "perfume-display", "liquor-shelf", "shop-basket", "watch-stand", "chocolates", "beanbag-orange",
    "beanbag-blue", "kids-chair", "kids-table", "toy-blocks", "rocking-horse", "toy-train",
    "teddy", "toy-box", "controller", "dartboard-2", "headphones", "cushion", "board-game",
    "cactus", "kids-drawing", "pin-map", "lifebuoy-deco", "porthole-mirror", "wheel-clock",
    "cruise-model", None, "table-sign", "jackpot-sign", "carpet-end", "rope-post", "monstera",
    "wall-tv", "vending-machine", "ice-cream-sign",
]
for i, name in enumerate(PROPS_5):
    if name:
        PIECES[name] = ("props-5", i, None, {})
# (Splash Academy's toy box seen from the side, the user's choice of four, 2026-11-27: a red painted chest, lid open,
# `create_map_object` e1926736, 1 generation; the four in `toy-box-side/` of `tries/`. The sheet's was at three-quarters.)
PIECES["toy-box"] = ("toy-box-chest", 0, None, {})
# (Magnum's club armchair and marble cocktail table, made again bigger for sitters facing us, row 32, the user, 2026-12-06: B of
# two, in their own colours; `magnums-group/README.md`. The old `marble-table` is deck 12's still.)
PIECES["club-armchair"] = ("club-armchair", 0, None, {})
PIECES["cocktail-table"] = ("cocktail-table", 0, None, {})
OWN |= {"club-armchair", "cocktail-table"}
TALL_2 = [
    "slot-side", "slot-pair", None, None, "arcade-cabinet", "claw-machine", "pinball", "foosball",
    "air-hockey", "atm", "easel-painting", "tv-console", "play-kitchen", "dancer-statue",
    "beanbags", "kids-bookshelf",
]
for i, name in enumerate(TALL_2):
    if name:
        PIECES[name] = ("tall-2", i, None, {})
# (Deck 7's three easels, the user, 2026-12-07: the sheet's "is hanging in the air with its back leg ... make three different
# versions": a whale's tail, a sea captain, the old sunset, every leg on the floor, in their own colours; edits of the sheet's
# easel, `assets/source/things/tries/easels/`. And the gallery's cat, 140 m, item 6: Bumbot as a Renaissance nobleman, the user's HA of
# four, `assets/source/things/tries/cat-portrait/`.)
for _n in ("easel-whale", "easel-captain", "easel-sunset", "easel-cat"):
    PIECES[_n] = (_n, 0, None, {})
    OWN.add(_n)
# (The Arcade's, made over, the user, 2026-12-07: already washed, toward its own wall: tools/build_arcade.py.)
for _n in ("arcade-space", "arcade-race", "arcade-sunset"):
    PIECES[_n] = (_n, 0, None, {})
    OWN.add(_n)
PIECES["roulette"] = ("casino-drawn", 0, None, {})
PIECES["blackjack"] = ("casino-drawn", 1, None, {})
PIECES["balcony-front"] = ("casino-drawn", 2, None, {})
# Deck 10's bridge (2026-11-06): the sheet drew everything about her height; each is shrunk to its
# real size next to her (59 px, about 1.65 m).
BRIDGE_1 = [
    ("bridge-console", 46), ("helm-console", 44), ("captain-chair", 50), ("officer-chair", 38),
    ("engine-telegraph", 42), ("radar-pedestal", 46), ("chart-table", 34), ("ecdis-stand", 46),
    ("binnacle", 44), ("bridge-monitors", None), ("radio-desk", 40), ("clock-barometer", None),
    ("wing-console", 40), ("coffee-counter", 44), ("alarm-panel", 59), ("logbook-lectern", 42),
]
for i, (name, h) in enumerate(BRIDGE_1):
    PIECES[name] = ("bridge-1", i, None, {"height": h} if h else {})
# Deck 11's sheets (NCL's plan, the user's photos, 2026-11-06), the tall pieces shrunk to her scale.
TALL_3 = [
    ("treadmill", 50), ("exercise-bike", 44), ("rowing-machine", 30), ("weight-bench", 42),
    ("dumbbell-rack", 34), ("cross-trainer", 56), ("massage-table", 30), ("sauna-bench", 36),
    ("sauna-stove", 28), ("salon-chair", 40), ("hood-dryer", 52), ("salon-mirror", 36),
    ("spa-desk", 40), ("manicure-table", 40), ("yoga-rack", 40), ("bamboo", 60),
]
TALL_4 = [
    ("hot-tub", 40), ("pool-bar", None), ("parasol", None), ("pool-shower", None),
    ("towel-cart", 36), ("buffet-hot", 44), ("buffet-salad", 44), ("juice-station", 42),
    ("coffee-station", 40), ("ice-cream-machine", 44), ("ice-cream-counter", 40),
    ("cafe-blue-chair", 34), ("cafe-wood-table", 27), ("wicker-chair", 32), ("round-white-table", 27),
    ("planter-palm", None),
]
for sheet, pieces in (("tall-3", TALL_3), ("tall-4", TALL_4)):
    for i, (name, h) in enumerate(pieces):
        PIECES[name] = (sheet, i, None, {"height": h} if h else {})
# Topsiders' bar taller (the user, 2026-12-14: "make the bar taller in order to show the barman's head"; "11X, but remove the far poles"): the sheet's own,
# its posts 20 px longer and the two inner ones out, by rule (`pool-bar-tall/make.py`).
PIECES["pool-bar"] = ("pool-bar-tall", 0, None, {})
PROPS_6 = [
    "spa-towels", "oil-bottles", "spa-candle", "spa-stones", "cucumber-water", "bathrobe",
    "spa-slippers", "hair-dryer", "shampoo", "comb-jar", "nail-polish", "lotion", "dumbbells",
    "kettlebell", "gym-bottle", "yoga-mat", "gym-towel", "medicine-ball", "sunscreen", "flip-flops",
    "beach-bag", "swim-ring", "pool-noodle", "sun-hat", "striped-towel", "umbrella-cocktail",
    "beer-bucket", "fruit-tray", "salad-bowl", "bread-basket", "cake-slice", "pizza", "sushi",
    "eggs-bacon", "pancakes", "coffee-cup", "orange-juice", "water-glass", "cutlery-napkin",
    "napkin-holder", "salt-pepper", "ketchup-mustard", "white-plates", "tray-stack", "cone", "sundae",
    "cone-stack", "sprinkles", "chafing-dish", "soup-tureen", "fruit-bowl-2", "cheese-board",
    "croissants", "lemonade", "iced-coffee", "teapot", "small-plant", "bud-vase", "life-ring-rope",
    "whistle", "thermometer", "folded-umbrella", "chalkboard", "fish-lemon",
]
# Drawn about 28 px whatever they are: each shrunk to its real size next to her (a cup is a few px).
PROPS_6_HEIGHT = {
    "spa-towels": 10, "oil-bottles": 9, "spa-candle": 7, "spa-stones": 8, "cucumber-water": 10,
    "bathrobe": 30, "spa-slippers": 5, "hair-dryer": 9, "shampoo": 9, "comb-jar": 9, "nail-polish": 5,
    "lotion": 8, "dumbbells": 9, "kettlebell": 10, "gym-bottle": 9, "yoga-mat": 8, "gym-towel": 8,
    "medicine-ball": 11, "sunscreen": 7, "flip-flops": 4, "beach-bag": 14, "swim-ring": 18,
    "pool-noodle": 10, "sun-hat": 7, "striped-towel": 8, "umbrella-cocktail": 8, "beer-bucket": 11,
    "fruit-tray": 6, "salad-bowl": 6, "bread-basket": 7, "cake-slice": 6, "pizza": 5, "sushi": 5,
    "eggs-bacon": 4, "pancakes": 6, "coffee-cup": 5, "orange-juice": 6, "water-glass": 6,
    "cutlery-napkin": 7, "napkin-holder": 5, "salt-pepper": 5, "ketchup-mustard": 7, "white-plates": 10,
    "tray-stack": 9, "cone": 7, "sundae": 7, "cone-stack": 8, "sprinkles": 7, "chafing-dish": 8,
    "soup-tureen": 8, "fruit-bowl-2": 7, "cheese-board": 6, "croissants": 5, "lemonade": 9,
    "iced-coffee": 7, "teapot": 7, "small-plant": 12, "bud-vase": 9, "life-ring-rope": 22,
    "whistle": 4, "thermometer": 12, "folded-umbrella": 30, "chalkboard": 30, "fish-lemon": 6,
}
for i, name in enumerate(PROPS_6):
    PIECES[name] = ("props-6", i, None, {"height": PROPS_6_HEIGHT[name]})
# The spa's massage tables and the round side table, remade (the user, 2026-11-22: "the masseuse is huge and the guest
# is tiny"): generated at their own size, the user's 3 and 2 of four (`massage-table-2/`, `side-table-2/` READMEs). The
# side table is every round side table on board (deck 12's, the cake's, the balconies', the reading nook's).
PIECES["massage-table"] = ("massage-table-2", 0, None, {})
PIECES["side-table"] = ("side-table-2", 0, None, {})
# The Great Outdoors' and the Garden Café's tables and chairs, remade side-on (the user, 2026-11-22: the wicker tries
# "too garbled", the round white table stretched taller "too distorted"): a round café table and an armchair, the
# user's 5 of eight each, made beige (`patio-table/beige.py`; READMEs). Her husband sits in one at his table, its near
# arm drawn in front of him.
PIECES["patio-chair"] = ("patio-chair", 0, None, {})
PIECES["patio-table"] = ("patio-table", 0, None, {})
PIECES["patio-chair-arm"] = ("patio-chair-arm", 0, None, {})   # (drawn in front of him: `patio-chair-arm/`)
# The parasol over the Great Outdoors' reader, its pole 28 px longer (the user, 2026-12-15, 11CV; `parasol-tall/README.md`).
PIECES["parasol-tall"] = ("parasol-tall", 0, None, {})
OWN.add("parasol-tall")
# The candle on her table (the user, 2026-12-15, 11DA; `table-candle/README.md`).
PIECES["table-candle"] = ("table-candle", 0, None, {})
OWN.add("table-candle")
# The sauna's bench straight on (the user, 2026-12-15: "a view from the side, not a bit at an angle as they are now"; 11DT; `sauna-bench-2/make.py`), its seat as high as the
# old one's: the massage's guest sits on it.
PIECES["sauna-bench"] = ("sauna-bench-2", 0, None, {})
OWN.add("sauna-bench")
# The spa's salon made again (the user, 2026-12-15: "The props are disproportionate, and so is the lady sitting there"; tools/build_salon.py, its sources
# assets/source/people/sneezer-raw/): a dressing table with its lit mirror, the chair in front of it, the hood dryer with its chair (the
# man in it is the game's) and the manicure table. In their own colours.
for _n in ("salon-station", "salon-chair", "hood-dryer", "manicure-table"):
    PIECES[_n] = (f"{_n}-2", 0, None, {})
    OWN.add(_n)
# The spa's reception redecorated (the user, 2026-12-15, 11DX and 11EA; `spa-reception/README.md`): its counter, the towels' cabinet, the water dispenser on
# its cabinet, the bamboo in a container seen straight on (Teppanyaki's on deck 12 too). In their own colours.
# (The gym's silver weight machine, 2026-12-17, 11EQ: `assets/source/gym/README.md`.)
# (The aerobics studio's low shelf with its small things, 2026-12-17: `assets/source/aerobics/README.md`.)
# (Its slippers under the two bathrobes by the sauna too, 11EB: side on, 7 px tall; the sheet's own pair was 5 x 5 px, "too tiny": `spa-slippers/README.md`.)
for _n in ("spa-counter", "spa-towel-cabinet", "spa-drinks", "bamboo-box", "spa-slippers", "gym-shelf", "gym-stack"):
    PIECES[_n] = (_n, 0, None, {})
    OWN.add(_n)
# The chairs the diners sit on, redrawn side-on (the user, 2026-11-26: the old ones "facing wrong direction"; their
# README): the Seven Seas' and the Four Seasons' dining chair, the Internet Café's office chair, the Sushi Bar's stool.
for _side in ("dining-chair-side", "office-chair-side", "sushi-stool"):
    PIECES[_side] = (_side, 0, None, {})
# The Four Seasons' grey velvet armchair, and its near arm, drawn over who sits in it (the user, 2026-12-15, from the photos of
# the room; `tools/build_seasons.py --chairs`, `assets/source/seasons/README.md`). Their own colours.
for _velvet in ("velvet-chair", "velvet-chair-arm"):
    PIECES[_velvet] = (_velvet, 0, None, {})
    OWN.add(_velvet)
# And their tables and La Cucina's chairs, bigger (the user, 2026-11-26: "too low and too small"; `cucina-table/README.md`).
for _big in ("cucina-chair", "cucina-table", "seas-table-flowers", "seas-table-dinner", "cafe-desk", "office-chair-arm", "footrest", "cafe-desk-under"):
    PIECES[_big] = (_big, 0, None, {})
# The Internet Café's printer, smaller, on a desk of its own (the user, 2026-12-03: "This printer needs to be smaller, and
# sit on an office desk table"): the café's desk with its monitor and PC taken out (`cafe-desk-bare/make.py`) and a
# generated printer, the user's try 6 (`printer-small/README.md`).
# (And Tradewinds' nine, in their own colours, the user, 2026-12-18, 7J: assets/source/tradewinds/cut.py.)
TRADEWINDS = ("tw-perfume", "tw-tees", "tw-mannequin", "tw-crates", "tw-checkout", "tw-glasses", "tw-hats", "tw-showcase", "tw-luggage")
OWN |= set(TRADEWINDS)
# (And the gangway lobby's four, in their own colours, the user, 2026-12-19, 4A: tools/build_gangway.py.)
GANGWAY = ("gw-desk", "gw-scanner", "gw-trays", "gw-banner")
OWN |= set(GANGWAY)
# (And the casino's tables and chair, in their own colours, the user, 2026-12-19, 7T: assets/source/casino/furniture.py. The ones drawn by hand, `roulette`, `blackjack` and `casino-stool`, stand nowhere now.)
CASINO = ("cs-roulette", "cs-blackjack", "cs-chair")
OWN |= set(CASINO)
for _cafe in ("cafe-desk-bare", "printer-small", *CAFE, *TRADEWINDS, *GANGWAY, *CASINO):
    PIECES[_cafe] = (_cafe, 0, None, {})
# Shore excursions' fourth poster (the user, 2026-11-29, of the fourth of those who browse its wall, who stood at the
# orchid: "hang another picture for her to admire, right to the flower"; their choice of four tries, the sailing
# boat): generated at the posters' size with the fjord poster as its style (`poster-4/README.md`).
PIECES["poster-sail"] = ("poster-sail", 0, None, {})
# Deck 7's forward plaque wall: the user's watercolour of a reader small in a gold frame, in the certificate's place, its
# photo slot (`pic_plaque`; the user, 2026-12-06: "BT, 20%, but it also pulses"; `plaque-reader/README.md`). Its own colours.
PIECES["plaque-reader"] = ("plaque-reader", 0, None, {})
OWN.add("plaque-reader")
# The tangerines' seats (plan-the-rest §7d, the user's choices of 2026-11-25; `assets/source/things/tangerine-seats/`,
# its README has the jobs): a room-service tray on a slim chrome stand in two loads, in the early side table's place; a
# low bowl of grapes, a green apple and a banana; the dessert cart with a plate for its right dome and the room-service
# cart with a plate by its dome, each an inpaint of the game's own piece. In their own colours.
for _seat in ("roomtray-dome", "roomtray-cup", "fruit-bowl-green", "dessert-trolley-plate", "service-cart-plate"):
    PIECES[_seat] = (_seat, 0, None, {})
    OWN.add(_seat)
# The checkpoints' own doors (plan-the-rest §7e, the user, 2026-11-26: all four tries, "let's use all"): two padded
# theatre doors and two dark wood ones, each on the crew door's frame with its lit twin swung ajar by the same rule
# (`tools/build_checkpoint_doors.py`; `assets/source/ship/checkpoint-doors/`, its README has the jobs). In their own
# colours; the ajar ones reach 3 px under the floor, as `door-crew-ajar`.
CHECKPOINT_DOORS = ("door-theatre-red", "door-theatre-navy", "door-walnut", "door-mahogany")
for _door in CHECKPOINT_DOORS:
    for _n in (_door, f"{_door}-ajar"):
        PIECES[_n] = (_n, 0, None, {})
        OWN.add(_n)
# The corridors' sticker doors a little open (the user, 2026-11-30: the minibar's door "great, let's apply the same door
# visual logic to the doors that open when the trays and the newspapers are being handed out"): each made on its own shut
# door by the plain ajar door's rule (`assets/source/things/tries/deck4/door-ajar/make_all.py`), the `-bg` twin washed here.
for _n in (1, 2, 3):
    PIECES[f"door-cabin-stickers-{_n}-ajar"] = (f"door-cabin-stickers-{_n}-ajar", 0, None, {})
# The main console runs on into the helm's frame (the user saw its end cut off): joined whole.
PIECES["bridge-console"][3]["join"] = (0, 18)
PIECES["helm-console"][3]["from_x"] = 22
# Deck 12's sheets (NCL's plan, the user's photos, 2026-11-07), shrunk to her scale.
TALL_5 = [
    ("basketball-hoop", 118), ("golf-net", 80), ("cue-rack", 48), ("kids-slide", 46),
    ("mushroom-fountain", 62), ("champs-bar", 40), ("sports-tv", 24), ("ceiling-fan", 12),
    ("navy-sofa", 30), ("cane-chair", 34), ("flower-pedestal", 50), ("trophy-cabinet", 64),
    ("beer-fridge", 60), ("champs-stool", 40), ("putting-flag", 30), ("deck-steps", 40),
]
TALL_6 = [
    ("teppanyaki-grill", 32), ("sushi-counter", 40), ("paper-lantern", 18), ("shoji-screen", 62),
    ("steak-booth", 42), ("wine-cabinet", 66), ("carving-trolley", 34), ("bistro-bar", 54),
    ("bistro-chair", 36), ("bistro-table", 28), ("cantina-bar", 40), ("mexican-chair", 38),
    ("saguaro", 54), ("pinata", 24), ("tequila-barrel", 30), ("mexican-table", 28),
]
for sheet, pieces in (("tall-5", TALL_5), ("tall-6", TALL_6)):
    for i, (name, h) in enumerate(pieces):
        PIECES[name] = (sheet, i, None, {"height": h})
        # tall-5 wrote each piece's name in its frame's top rows (all but the stool's): blanked
        # (`caption`, the rows to clear).
        if sheet == "tall-5" and name != "champs-stool":
            PIECES[name][3]["caption"] = 8
# Two of its names ran onto a second line (the user saw the mushroom's).
PIECES["cue-rack"][3]["caption"] = 13
PIECES["mushroom-fountain"][3]["caption"] = 12
# The kids' pool's mushroom without the water hanging from its cap (the user, 2026-12-05: "clean everything that's
# hanging from it, that looks weird"): `mushroom-dry/README.md`.
PIECES["mushroom-fountain"][3]["picture"] = "mushroom-dry/mushroom-fountain.png"
PROPS_7 = [
    ("margarita", 8), ("tacos", 5), ("nachos", 6), ("guacamole", 6), ("sombrero", 8), ("maracas", 9),
    ("hot-sauce", 8), ("tequila", 10), ("sake-set", 8), ("chopsticks", 5), ("nigiri", 5),
    ("miso-soup", 6), ("soy-sauce", 7), ("fried-rice", 6), ("bonsai", 12), ("lucky-cat", 10),
    ("steak-plate", 5), ("red-wine", 8), ("creme-brulee", 5), ("macarons", 6), ("baguette", 6),
    ("jar-candle", 6), ("rose-glass", 11), ("pepper-grinder", 9), ("bouquet", 12), ("ring-cushion", 5),
    ("pillar-candle", 14), ("pew-bow", 10), ("basketball", 9), ("volleyball", 9), ("golf-bag", 32),
    ("golf-balls", 9), ("shuffle-disc", 3), ("beer-pint", 8), ("chicken-wings", 6), ("peanuts", 5),
    ("foam-finger", 12), ("football-scarf", 12), ("rubber-duck-2", 6), ("bucket-spade", 9),
    ("arm-bands", 6), ("water-pistol", 8), ("toy-crocodile", 10), ("goggles", 4), ("martini", 8),
    ("olives", 5), ("menu-card", 8), ("brass-lamp", 14), ("ice-bucket", 11), ("reserved-sign", 4),
    ("folded-napkin", 6), ("butter-bread", 6), ("water-jug", 9), ("small-cactus", 10),
    ("chili-string", 16), ("paper-fan", 8), ("iron-teapot", 7), ("rice-bowl", 5), ("knife-block", 9),
    ("salt-shaker", 6), ("dessert-plate", 6), ("leafy-plant", 14), ("round-clock", 14), ("tissue-box", 6),
]
for i, (name, h) in enumerate(PROPS_7):
    PIECES[name] = ("props-7", i, None, {"height": h})
# Each cabin deck's own framed pictures between its doors (plan-the-rest §6, the user's choice, 2026-11-24): PixelLab
# map objects, one each, cut to their frames by `assets/source/ship/deck-pictures/clean.py` (its NAMES, this order).
DECK_PICTURES = {4: ["roster", "lifejacket", "escape-plan", "firstaid", "lifeboat"],
                 5: ["ship-sea", "ship-harbour", "ship-islands", "ship-bow"],
                 6: ["chart-harbour", "port-town", "islands", "chart-rose"],
                 8: ["waves", "lighthouse", "sailboat", "sunset"],
                 9: ["fern", "flower", "lemon", "monstera"],
                 10: ["liner", "bow", "night", "funnels"]}
for i, name in enumerate(f"picture-d{d}-{n}" for d, ns in DECK_PICTURES.items() for n in ns):
    PIECES[name] = ("deck-pictures", i, None, {})
# The hot tub was drawn with its bottom curving up as if seen from above: it stands flat on the deck
# (the user saw it hang in the air).
PIECES["hot-tub"][3]["flat"] = True
# The grand piano's far legs stopped short of the floor (the user saw it float, 2026-11-07).
PIECES["grand-piano"][3]["legs"] = 8
# The Spinnaker's piano made again (the user, 2026-12-05, refinement 10: "It has to be shown more from the side"): one
# generated at the game's size with Magnum's piano as its style, try 1 of four (`assets/source/ship/spinnaker-piano/`),
# in its own colours as Magnum's is.
PIECES["grand-piano"][3]["picture"] = "spinnaker-piano/piano.png"
# The notice board's red notice with a white cat on it read as a lost-cat poster, a hint (the user,
# 2026-11-15: "I don't want such hints"): painted over as a plain notice of text lines, like the
# others pinned beside it (`paint`: boxes x0, y0, x1, y1 inclusive, in the finished piece's pixels).
PIECES["notice-board"][3]["paint"] = [(4, 7, 9, 13, "#ffffff"), (4, 8, 8, 8, "#7f708a"),
                                      (4, 10, 8, 10, "#7f708a"), (4, 12, 7, 12, "#7f708a")]


def load(sheet, frame, from_x=0, join=None, caption=0, keep=None):
    img = Image.open(SRC / sheet / f"frame_{frame}.png").convert("RGBA")
    if caption:
        # The sheet wrote each piece's name across the frame's top rows: blanked.
        img.paste((0, 0, 0, 0), (0, 0, img.width, caption))
    img = img.crop((from_x, 0, img.width, img.height))
    if join:
        a, b = join
        rest = Image.open(SRC / sheet / f"frame_{frame + 1}.png").convert("RGBA").crop((a, 0, b, img.height))
        whole = Image.new("RGBA", (img.width + rest.width, img.height))
        whole.paste(img, (0, 0))
        whole.paste(rest, (img.width, 0))
        img = whole
    if keep:
        # (Its own canvas kept, down to the floor row, but only columns `whole` (from, to), the same for each:
        # pieces that must stand at the same spot as each other, their middle the canvas's.)
        box = img.getbbox()
        x0, x1 = keep
        assert box[0] >= x0 and box[2] <= x1, (sheet, frame, box)
        # (Their tops cut to what is drawn: they stand on their bottom row, so that changes nothing.)
        return img.crop((x0, box[1], x1, box[3]))
    return img.crop(img.getbbox())


def flat_base(img):
    """Run each column of a piece down to its bottom row in its lowest colour, so it stands flat."""
    img = img.copy()
    px = img.load()
    for x in range(img.width):
        ys = [y for y in range(img.height) if px[x, y][3] > 128]
        if ys:
            for y in range(ys[-1] + 1, img.height):
                px[x, y] = px[x, ys[-1]]
    return img


def leg_base(img, reach):
    """Run each leg down to the bottom row: columns that end within `reach` px of it (the piano drawn
    a little in perspective, its far legs short of the floor); the rest stay as drawn."""
    img = img.copy()
    px = img.load()
    for x in range(img.width):
        ys = [y for y in range(img.height) if px[x, y][3] > 128]
        if ys and img.height - 1 - reach <= ys[-1] < img.height - 1:
            for y in range(ys[-1] + 1, img.height):
                px[x, y] = px[x, ys[-1]]
    return img


def shrink(img, height):
    """Box-resample a piece down to `height` px tall, keeping its proportions; the edge pixels the
    resample half-covers are either kept whole or dropped."""
    w = max(1, round(img.width * height / img.height))
    out = img.resize((w, height), Image.BOX)
    out.putalpha(out.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
    return out


def fill_body(img):
    """Fill the transparent body inside a door's frame with cabin wood."""
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][3] < 128:
                px[x, y] = (*CABIN_WOOD, 255)
    return img


def plain_runs(img, axis):
    """Indices of rows (axis 0) or columns (axis 1) identical to the next one."""
    n = img.height if axis == 0 else img.width
    line = (lambda i: img.crop((0, i, img.width, i + 1)).tobytes()) if axis == 0 else \
           (lambda i: img.crop((i, 0, i + 1, img.height)).tobytes())
    return [i for i in range(n - 1) if line(i) == line(i + 1)]


def grow(img, lo, hi):
    """Repeat one plain row between rows lo and hi (the middle one), or the middle row if none."""
    rows = [r for r in plain_runs(img, 0) if lo < r < hi] or [(lo + hi) // 2]
    r = rows[len(rows) // 2]
    top, rest = img.crop((0, 0, img.width, r + 1)), img.crop((0, r, img.width, img.height))
    grown = Image.new("RGBA", (img.width, img.height + 1))
    grown.paste(top, (0, 0))
    grown.paste(rest, (0, r + 1))
    return grown


def fit(img, width, height, lever=None):
    """Grow or shrink a door through its plain stretches, never resampling. With `lever`, rows go
    in below the lever until it sits LEVER pixels above the floor, the rest above it."""
    if lever is not None:
        while img.height - lever < LEVER and img.height < height:
            img = grow(img, lever + 3, img.height - 3)
        while img.height < height:
            img = grow(img, 3, lever - 3)
            lever += 1
    while img.height < height:
        img = grow(img, img.height // 2, img.height - 3)
    while img.height > height:
        rows = [r for r in plain_runs(img, 0) if 2 < r < img.height - 3]
        r = rows[len(rows) // 2]
        img = _drop(img, r, 0)
    while img.width > width:
        cols = [c for c in plain_runs(img, 1) if 2 < c < img.width - 3]
        if not cols:
            break
        img = _drop(img, cols[len(cols) // 2], 1)
    return img


def _drop(img, i, axis):
    if axis == 0:
        a, b = img.crop((0, 0, img.width, i)), img.crop((0, i + 1, img.width, img.height))
        out = Image.new("RGBA", (img.width, img.height - 1))
        out.paste(a, (0, 0))
        out.paste(b, (0, i))
    else:
        a, b = img.crop((0, 0, i, img.height)), img.crop((i + 1, 0, img.width, img.height))
        out = Image.new("RGBA", (img.width - 1, img.height))
        out.paste(a, (0, 0))
        out.paste(b, (i, 0))
    return out


def muted(img, k=MUTE):
    px = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a:
                dst[x, y] = (*(round(c + (w - c) * k) for c, w in zip((r, g, b), WALL)), a)
    return out


# "<name>-w6", 6%, for the theatre's own pieces (the user, 2026-11-24, near-catch 3's new stage: it "pops out too
# much. We need to remove a bit of a wash of the props that surround it, and add a bit of a wash to the stage, so that
# everything meets in the middle"; the stage's picture is washed 12%, `STAGE_WASH` in tools/build_stage.py).
MUTE_W6 = 0.06
THEATRE = {"theatre-seat-side", "speaker-stack"} | {f"audience-{k}" for k in range(AUDIENCE_N)}
# "<name>-w8", 8%, for Magnum's pieces (the user, 2026-12-05, of its own colours, then 12%, shown with the new pianist:
# "Let's make the props 8%"; the pianist is washed 20%, `WASH` in tools/build_pianist.py).
MUTE_W8 = 0.08
MAGNUMS = {"back-bar", "bar-counter", "chrome-stool", "marble-table", "leather-club-chair", "deco-lamp", "painting-sea",
           "painting-flowers", "brass-ceiling-lamp", "club-armchair", "cocktail-table"}


def twins(pieces, name):
    """The lighter twins of a piece: "-lt" (12%) and "-w20" (20%), which `tools/wash_levels.py` gives each place
    in the map and the world (the user's levels, 2026-11-20), but for doors and railings, which keep "-bg"; and
    "-w6" for the theatre's, "-w8" for Magnum's."""
    if name in THEATRE:
        pieces[f"{name}-w6"] = muted(pieces[name], MUTE_W6)
    if name in MAGNUMS:
        pieces[f"{name}-w8"] = muted(pieces[name], MUTE_W8)
    if name in LIGHT or not name.startswith(WASH_KEEP):
        pieces[f"{name}-lt"] = muted(pieces[name], MUTE_LIGHT)
    if not name.startswith(WASH_KEEP):
        pieces[f"{name}-w20"] = muted(pieces[name], MUTE_W20)


def level_frame(img, frame, cut, more):
    """An open door's frame made the closed door's equal (the user, 2026-11-14: "A closed door
    frame is leveled correctly with the floor. An open door's frame is not on the same level. Make
    both frames equal. Both in height and in ground level"). The sheet drew the open door's leaf
    swung toward us, so its free edge hangs over the frame's top and under its foot, and the
    whole was fitted to a door's height: the frame itself came 69 px high where the closed one is
    74, 3 px off the floor, and 33 px wide where the closed one is 29. Here the frame is made
    74 x 29: `more`, plain rows drawn twice; `cut`, plain columns of the leaf taken out. The leaf
    keeps its corners over the frame's top (2 px) and under its foot (3 px: the user, "It is ok
    that they cross the red line here, that makes them look more real"; a first try cut it off
    level with the floor), so the piece is 79 px high and its last 3 rows are under the floor
    line. Returns the piece and that number: it goes into the atlas as the frame's `foot`, and the
    game stands the piece by it (`setDoorArt` in the ship scene), so that its frame is exactly
    where the closed door's is."""
    top, foot = frame
    assert img.size == (33, 74), img.size
    cols = [x for x in range(img.width) if x not in cut]
    rows = [y for y in range(img.height) for _ in range(2 if y in more else 1)]
    out = Image.new("RGBA", (len(cols), len(rows)), (0, 0, 0, 0))
    for j, y in enumerate(rows):
        for i, x in enumerate(cols):
            out.putpixel((i, j), img.getpixel((x, y)))
    under = img.height - 1 - foot
    assert out.size == (DOOR[0] + 1, top + DOOR[1] + under), out.size
    # (Mirrored: the sheet hinged the open door on the left, its handle at the right; the closed
    # door's handle is at the left, and both are seen from the corridor. The user saw it.)
    return out.transpose(Image.FLIP_LEFT_RIGHT), under


def reframe(img, closed, opening, inner, wider):
    """An open door put into its closed twin's frame (the user, 2026-11-14, on seeing the two
    side by side: "the frames differ now, also in color. Fix that"). The sheet drew the open cabin
    door in a dark frame 30 px wide; the closed one's is the corridor's warm wood, 34 px. The
    result is the closed door's picture with what shows in its `opening` (x0, y0, x1, y1) replaced
    by what shows in the open door's own (`inner`): its leaf and the light behind it, made as
    wide as the opening by drawing the columns `wider` twice (plain ones of the leaf, and the
    strip of light at its edge, so the door stands a little further open)."""
    ox0, oy0, ox1, oy1 = opening
    ix0, iy0, ix1, iy1 = inner
    # (Right to left: the sheet hinged the open door on the left, its handle at the right, and the
    # closed door's handle is at the left. Seen from the same side, the leaf is mirrored.)
    cols = [x for x in range(ix1, ix0 - 1, -1) for _ in range(1 + wider.count(x))]
    assert len(cols) == ox1 - ox0 + 1 and iy1 - iy0 == oy1 - oy0, (len(cols), opening, inner)
    out = closed.copy()
    for j in range(oy1 - oy0 + 1):
        for i, x in enumerate(cols):
            out.putpixel((ox0 + i, oy0 + j), img.getpixel((x, iy0 + j)))
    # (The threshold under the opening: the light falls on it, as the sheet drew.)
    for i, x in enumerate(cols):
        px = img.getpixel((x, iy1 + 1))
        if px[3]:
            out.putpixel((ox0 + i, oy1 + 1), px)
    return out


FEET = {f"{d}-ajar": 3 for d in CHECKPOINT_DOORS}   # pieces that reach under the floor line, and by how many px (the atlas's `foot`)


def build():
    pieces = {}
    for name, spec in PIECES.items():
        sheet, frame, size, opts = spec
        img = load(sheet, frame, opts.get("from_x", 0), opts.get("join"), opts.get("caption", 0), opts.get("whole", False))
        if opts.get("legs"):
            img = leg_base(img, opts["legs"])
        if opts.get("flat"):
            img = flat_base(img)
        if opts.get("fill"):
            img = fill_body(img)
        if size:
            img = fit(img, *size, lever=opts.get("lever"))
        if opts.get("height"):
            img = shrink(img, opts["height"])
        if opts.get("picture"):
            # (A finished piece mended by hand or by a redraw, kept in the sources at the piece's size: used in its
            # place, from here on as any other.)
            img = Image.open(SRC / opts["picture"]).convert("RGBA")
        if name not in OWN:
            img = palettize(img)
        if name in BRIGHTEN:
            k = BRIGHTEN[name]
            img.putdata([(min(255, round(r * k)), min(255, round(g * k)), min(255, round(b * k)), a)
                         for r, g, b, a in img.get_flattened_data()])
        for x0, y0, x1, y1, colour in opts.get("paint", ()):
            img.paste(colour, (x0, y0, x1 + 1, y1 + 1))
        if name in RECOLOUR:
            px, swaps = img.load(), {tuple(bytes.fromhex(k)): tuple(bytes.fromhex(v)) for k, v in RECOLOUR[name].items()}
            for y in range(img.height):
                for x in range(img.width):
                    if px[x, y][3] and px[x, y][:3] in swaps:
                        px[x, y] = swaps[px[x, y][:3]] + (px[x, y][3],)
        if opts.get("level"):
            img, FEET[name] = level_frame(img, **opts["level"])
            FEET[f"{name}-bg"] = FEET[name]
        pieces[name] = img
        pieces[f"{name}-bg"] = muted(img)
        twins(pieces, name)
        if name in SHADE:
            for twin in (f"{name}-bg", f"{name}-w20", f"{name}-lt"):
                if twin in pieces:
                    t = pieces[twin]
                    t.putdata([(round(r * SHADE[name]), round(g * SHADE[name]), round(b * SHADE[name]), a)
                               for r, g, b, a in t.getdata()])
    # (Once every piece is made: the ones that take another's frame.)
    for name, (_, _, _, opts) in PIECES.items():
        if opts.get("reframe"):
            r = opts["reframe"]
            pieces[name] = reframe(pieces[name], pieces[r["of"]], r["opening"], r["inner"], r["wider"])
            pieces[f"{name}-bg"] = muted(pieces[name])
            twins(pieces, name)

    # Shelf packing, tallest first, one pixel apart.
    order = sorted(pieces, key=lambda n: -pieces[n].height)
    width, x, y, shelf, frames = 512, 0, 0, 0, {}
    for name in order:
        img = pieces[name]
        if x + img.width > width:
            x, y, shelf = 0, y + shelf + 1, 0
        frames[name] = (x, y, img.width, img.height)
        x += img.width + 1
        shelf = max(shelf, img.height)
    atlas = Image.new("RGBA", (width, y + shelf))
    for name, (fx, fy, _, _) in frames.items():
        atlas.paste(pieces[name], (fx, fy))

    OUT.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT / "ship.png")
    meta = {"frames": {n: {"frame": {"x": x, "y": y, "w": w, "h": h}, "rotated": False, "trimmed": False,
                           "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h}, "sourceSize": {"w": w, "h": h},
                           **({"foot": FEET[n]} if n in FEET else {})}
                       for n, (x, y, w, h) in frames.items()},
            "meta": {"image": "ship.png", "size": {"w": atlas.width, "h": atlas.height}, "scale": "1"}}
    (OUT / "ship.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote assets/ship/ship.png ({atlas.width}x{atlas.height}, {len(frames)} pieces)")
    for name in PIECES:
        if PIECES[name][2]:
            print(f"  {name}: {pieces[name].width}x{pieces[name].height}")


if __name__ == "__main__":
    build()
