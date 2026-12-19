"""Generates the whole ship's map (maps/ship.json, Tiled JSON format) and the placeholder tileset
(assets/tiles/placeholder.png) from tools/ship_layout.py: every deck at its real length and
position, the bow on the left (GAME_DESIGN.md §5.3).

The art is placeholder: walls are tinted by what is there (venues, cabins, crew, the atrium) and
venues carry a sign. Positions come from the layout list in metres from the bow; edit that list,
not this file, to move things.

Run from the repo root:  python tools/build_ship_map.py
"""

import json
import math
import random
import struct
import zlib
from pathlib import Path
from population import BUFFET, DINERS, LIDO, PEOPLE, LIBRARY
from wash_levels import frame as wash_frame, table as wash_table

# Where the theatre's audience sit, per deck (m): their pictures have their own seats, so none is set there.
AUDIENCE = {d: [p["at"][1] for p in PEOPLE.values() if str(p.get("who", "")).startswith("aud_") and p["at"][0] == d] for d in (6, 7)}

from ship_layout import (ATRIUM, BOW, CORES, DECKS, EXTENT, FRONT_WALL, FUNNEL, HULL_PLAIN_TO, LENGTH, MAST, RADAR_MAST, PLAYABLE,
                         OUR_CABIN, LINEN_ROOM, CHAPEL, CREW_DECK, BRIDGE_WALL_M, SPA_WALL_M, PROMENADE, STAGE, TRUNKS, VENUES,
                         CARDS, REGIONS, FLIGHT_LOCKS, LANDING_FLAGS, BLOCKS, DOOR_LOCKS, END_WALL_LOCKS, CARD_SPOTS, TRIGGERS)

ROOT = Path(__file__).resolve().parent.parent
TILE = 16
PER_M = 3                                  # tiles per metre: 48px, so the ship is real length (§5.4)
# From the atrium staircase's foot to an arm's top, px along: 30 + 73 sin 120° (`HORSESHOE` in src/config.js).
HORSESHOE_TOP = 93
SEA = 30                                   # columns of open sea beyond the bow and the stern
COLS = SEA + LENGTH * PER_M + SEA

# Tile ids (1-based, as stored in Tiled layer data; 0 = empty).
(STEEL, FLOOR, LADDER_TOP, RAILING, LADDER, BACKWALL, TEAK, NAVY, WAINSCOT,
 VENUEWALL, CREWWALL, ATRIUMWALL, DIMWALL, CABIN_CARPET, DECK_PAINT, GLASS_RAIL, POOL_TILE, HULL,
 LOBBY_CARPET, MAHOGANY, CABIN_WALL, FRAMES, END_WALL_L, END_WALL_R, FRAMES_RIB, SLAB,
 EXT, EXT_SLAB, EXT_FIXED, EXT_FIXED_SLAB, EXT_EDGE_L, EXT_EDGE_R, EXT_CORNER_L, EXT_CORNER_R, HIDDEN,
 WALNUT, CUCINA_WALL, DINING_WALL, DINING_CARPET, DIAMOND_CARPET, ATRIUM_CARPET,
 BLISS_WALL, WINDJAMMER_WALL, GALLERY_WALL, THEATRE_WALL, BURL_WALL, WOOD_FLOOR, BLISS_CARPET,
 LIBRARY_CARPET, THEATRE_CARPET, LOBBY6_CARPET,
 KIDS_WALL, TEEN_WALL, CASINO_WALL, ARCADE_WALL, KIDS_CARPET, CASINO_CARPET, ARCADE_CARPET,
 BALCONY_RAIL, BRIDGE_WALL, BRIDGE_FLOOR, SPA_WALL, SAUNA_WALL, GYM_FLOOR, CAFE_WALL, CAFE_CARPET,
 SPINNAKER_CARPET, SUSHI_WALL, TEPPAN_WALL, BISTRO_WALL, CANTINA_WALL, CANTINA_FLOOR,
 CREW_FLOOR, SEVENSEAS_CARPET, BISTRO_CARPET, SUSHI_CARPET, TEPPAN_FLOOR) = range(1, 78)
TILE_COUNT = 77

# The furnished rooms' own walls and carpets (the user's photos, §5.3): the wall, and the carpet.
# La Cucina's first metres are the grey-blue wall its marble portico stands on.
ROOM_LOOK = {
    "Crew corridor (start)": (CREWWALL, CREW_FLOOR),
    "La Cucina": (WALNUT, DIAMOND_CARPET),
    "Four Seasons": (DINING_WALL, DINING_CARPET),
    "Seven Seas": (DINING_WALL, SEVENSEAS_CARPET),
    "Shore excursions, reservations": (VENUEWALL, LOBBY_CARPET),
    "Internet Café": (VENUEWALL, CABIN_CARPET),
    "Bliss Ultra Lounge": (BLISS_WALL, BLISS_CARPET),
    "Gift Shops, Perspectives Photo Studio": (DINING_WALL, WOOD_FLOOR),
    "Windjammer Bar": (WINDJAMMER_WALL, WOOD_FLOOR),
    "Photo Gallery": (GALLERY_WALL, WOOD_FLOOR),
    "Library": (WALNUT, LIBRARY_CARPET),
    "Stardust Lounge theatre": (THEATRE_WALL, THEATRE_CARPET),
    "Splash Academy": (KIDS_WALL, KIDS_CARPET),
    "Entourage": (TEEN_WALL, ARCADE_CARPET),
    "Magnum's": (WALNUT, DINING_CARPET),
    "Art Gallery": (GALLERY_WALL, WOOD_FLOOR),
    "Sun Club Casino": (CASINO_WALL, CASINO_CARPET),
    "Tradewinds": (DINING_WALL, WOOD_FLOOR),
    "Arcade": (ARCADE_WALL, ARCADE_CARPET),
    "Stardust Lounge balcony": (THEATRE_WALL, THEATRE_CARPET),
    "Bridge": (BRIDGE_WALL, BRIDGE_FLOOR),
    # Deck 11 (NCL's plan, the user's photos, 2026-11-06).
    "Spa reception": (SPA_WALL, WOOD_FLOOR),
    "Massage and sauna": (SAUNA_WALL, WOOD_FLOOR),
    "Salon": (SPA_WALL, WOOD_FLOOR),
    "Aerobics": (VENUEWALL, WOOD_FLOOR),
    "Fitness": (VENUEWALL, GYM_FLOOR),
    "Garden Café buffet, Ice Cream Bar": (CAFE_WALL, CAFE_CARPET),
    "Sports Bar": (WALNUT, WOOD_FLOOR),      # (the room itself is one picture: tools/build_sportsbar.py)
    # Deck 12 (NCL's plan, the user's photos, 2026-11-07).
    "Spinnaker Lounge": (DINING_WALL, SPINNAKER_CARPET),
    "Chapel lobby": (DINING_WALL, LOBBY_CARPET),
    "Champs Bar": (CAFE_WALL, WOOD_FLOOR),
    "Cagney's Steakhouse": (WALNUT, DINING_CARPET),
    "Sushi Bar": (SUSHI_WALL, SUSHI_CARPET),
    "Teppanyaki": (TEPPAN_WALL, TEPPAN_FLOOR),
    "Le Bistro": (BISTRO_WALL, BISTRO_CARPET),
    "Los Lobos Cantina": (CANTINA_WALL, CANTINA_FLOOR),
}
# (Bliss's wooden dance floor was tried: one carpet reads better, the user.)
CUCINA_FRONT = (150, 153.5)     # the portico stands on the grey-blue wall (tried in its middle: the user preferred this)
FURNISHED = {3, 4, 5, 6, 7, 8, 9, 10, 11, 12}     # decks furnished from the photos: no placeholder venue signs on them

# The outer shell (§5.3): the off-white plating seen from outside, and its colour.
# Where a deck steps back from the one below by less than SLOPE_MAX metres, the
# shell slopes across the step, so the outline runs smoothly like the real ship's; bigger steps
# (the mooring deck, the aft diner terrace) keep their open shape. EXT tiles are cut away while
# she is on their deck; EXT_FIXED ones never are.
SLOPE_MAX = 8
PLATING = "#e8eaec"
EXT_CUT = (EXT, EXT_SLAB)

# A cabin corridor stops short of the outer plating (the user, 2026-11-03): this many columns of the
# ship's structure (steel frames) lie between, then the corridor's end wall.
STRUCTURE_COLS = 8

# Each deck is 8 rows of air over a 1-row floor slab: 144px, a ceiling at ~2.2x her height (§5.4).
DECK_ROWS = 9
DECK_PITCH = DECK_ROWS * TILE
TOP_FLOOR_ROW = 3 * DECK_ROWS - 1          # deck 12's floor; above it, the roof, funnel and mast
FLOOR_ROW = {d: TOP_FLOOR_ROW + (12 - d) * DECK_ROWS for d in DECKS}
ROOF_ROW = FLOOR_ROW[12] - DECK_ROWS       # the roof over deck 12's indoor rooms
# The sea surface: two decks of hull (crew decks 1 and 2) show above it below deck 3, as in the
# user's photo of the whole ship, where the hull below the promenade is nearly five decks tall.
HULL_DECKS_BELOW = 2
WATER_ROW = FLOOR_ROW[3] + HULL_DECKS_BELOW * DECK_ROWS - 1
ROWS = WATER_ROW + 11                      # the hull below the waterline, down past the keel



WINDSCREEN_ROWS = 6              # the Spinnaker balcony's windscreen: 96 px, over her jump (68)
BRIDGE_HATCH_COL = SEA + 86      # 28.8 m: just inside the bridge on deck 10, just forward of the spa's wall on 11


def lock_text(lock):
    """A lock (ship_layout's FLIGHT_LOCKS, DOOR_LOCKS, END_WALL_LOCKS) as the game reads it:
    "card:off:-1", "oneway:1", "flag:bb2", "block:wedding"; "" for none."""
    return ":".join(str(v) for v in lock) if lock else ""


def region_at(deck, m, route="inside"):
    """The region (§6.1.3) a spot belongs to: the first whose boxes hold it."""
    for n, boxes in REGIONS.items():
        if any(d == deck and a <= m < b and rt == route for d, a, b, rt in boxes):
            return n
    return 0

# Deck 12's open stretch over deck 11's pool area, crossed by a side walk (§5.3), and deck 11's
# pools under it, metres from the bow. A pool is sunk two tiles into the deck.
POOL_OPENING = (115, 145)
POOLS = [(119, 131), (134, 140)]
POOL_DEPTH = 2 * TILE
# Every pool, (deck, from, to): deck 11's two, and deck 12's kids' pool (the user, 2026-11-07),
# each out of sight and out of the way from the deck under it.
ALL_POOLS = [(11, a, b) for a, b in POOLS] + [(12, 58.6, 62.4)]

# Passages between the indoors and an open deck with a deck door in them, seen from the side,
# opened with E (the user, 2026-11-07), by deck, metres from the bow: which way each door swings
# open (into the indoors, or out onto the deck where inside it would cover a stair lobby's DECK sign
# or the Sports Bar's dartboard). Deck 12's all; deck 11's to the pool deck, the Garden Café and the
# Great Outdoors (the user chose these; the other ways out to open decks keep their white end walls).
DOOR_PASSAGES = {12: {44: 1, 57.5: -1, 67: 1, 110: 1, 164: 1, 214: -1},
                 11: {110: 1, 160: -1, 210: 1}}      # (160: away from Washie, who stands just inside, 2026-12-14)


def deck_parts(deck):
    """The parts of a deck, bow to stern, (from, to, name, kind): its rooms and corridors (VENUES),
    its stair lobbies, the atrium (one part over all its decks)."""
    parts = [(a, b, f"{name} lobby", "core") for name, (a, b) in CORES.items()]
    if in_atrium(deck, sum(ATRIUM["span"]) / 2):
        parts.append((*ATRIUM["span"], "Atrium", "atrium"))
    parts += [(a, b, name, kind) for d, a, b, name, kind in VENUES if d == deck]
    return sorted(parts)


# Boundaries that have their own wall and door already: the bridge's, the spa's.
OWN_DOORS = {(10, BRIDGE_WALL_M), (11, SPA_WALL_M)}
# A door that swings its own way. The Library's aft door, into the stair lobby: Bumbot knocks the rope stand into it
# from the Library's side and it swings away from the knock (near-catch 2 remade, 2026-11-24).
# (And the Garden Café's into the aft lobby: the user, 2026-12-14, when Washie stood by it.)
# (And the gym's two, out of it: the forward one clear of the crew door beside it, the aft one of the man with the barbell: the user, 2026-12-17.)
OWN_SWING = {(6, 194): 1, (11, 194): 1, (11, 82): -1, (11, 102): 1}


# The walls across a deck whose open leaf is drawn over the checkpoint's door beside it (Cagney's forward end, the technical door: the user,
# 2026-12-19, "Make the door obscure the checkpoint door").
LEAF_OVER = {(12, 164)}


def part_doors():
    """Every boundary between two indoor parts of a deck, (deck, metres, swing): a wall with a door
    in it (the user, 2026-11-07). The door swings open away from a stair lobby, else aft; a one-way
    door (a push bar on its free side) away from its free side, as it is pushed (the user, 2026-11-18:
    "It opens in the wrong way")."""
    doors = []
    for deck in PLAYABLE:
        parts = deck_parts(deck)
        for (a0, b0, _, k0), (a1, b1, _, k1) in zip(parts, parts[1:]):
            m = a1
            if b0 != a1 or (deck, m) in OWN_DOORS or m in DOOR_PASSAGES.get(deck, {}):
                continue
            if not (indoor(deck, m - 0.5) and indoor(deck, m + 0.5)):
                continue
            swing = -1 if k1 == "core" else 1
            lock = DOOR_LOCKS.get((deck, m))
            if lock and lock[0] == "oneway":
                swing = -lock[1]
            swing = OWN_SWING.get((deck, m), swing)
            doors.append((deck, m, swing))
    return doors


def swings_in(deck, m):
    """Does the door at `m` metres on `deck`, a stair lobby's forward end, open into the lobby (over its first panel)?"""
    return any(d == deck and at == m and swing == 1 for d, at, swing in part_doors())


def passage_wall_col(deck, m):
    """The wall's column where the indoors meet an open deck at `m` metres on `deck`."""
    c = col(m)
    return c if indoor(deck, metres(c)) else c - 1


WALL_FOR = {"venue": VENUEWALL, "cabins": CABIN_WALL, "crew": CREWWALL, "start": BACKWALL}


def col(m):
    """The column at `m` metres from the bow."""
    return SEA + round(m * PER_M)


def metres(c):
    """Metres from the bow at the middle of column `c`."""
    return (c - SEA + 0.5) / PER_M


# A thing on the round side table stands 2 px into its top, the top's rim in front of its foot (the user, 2026-11-22).
ON_SIDE_TABLE = 2
# And on the round patio tables of the Great Outdoors and the Garden Café (the user, 2026-11-22): 3 px into the top.
ON_PATIO_TABLE = 3


def exact_x(m):
    """Pixel x at exactly `m` metres from the bow (not snapped to a column)."""
    return SEA * TILE + round(m * PER_M * TILE)


def x_of(m):
    """Pixel x at `m` metres from the bow (the middle of its column)."""
    return col(m) * TILE + TILE // 2


def floor_y(deck):
    """Pixel y of the walkable top of a deck's floor."""
    return FLOOR_ROW[deck] * TILE


def walk_y(deck):
    """Where she stands on `deck` in the atrium: its side walks are level with the deck's floor."""
    return floor_y(deck)


def funnel_ladder_col():
    """The technical ladder beside the funnel housing, deck 12 up to the roof (§5.1)."""
    return col(FUNNEL[0]) - 3


def clear_of_ladders(deck, m):
    """Is a door at `m` on `deck` clear of every ladder (doors and ladders must not overlap)?"""
    return deck != 12 or abs(m - metres(funnel_ladder_col())) > 1.5


def stem_x(row):
    """The stem's exact x in pixels at a (fractional) tile row: the smooth line the game draws."""
    return (SEA + stem_m(row) * PER_M) * TILE


# The stern's counter (the user, 2026-11-14: "it is a straight vertical line now. Make it similar to
# the real ship. Without touching the playable decks"): under deck 3's floor, where no deck is
# played, the transom curves forward down to the waterline as in the user's side photo, plumb at
# its top and raking in more and more toward the water. How far forward of the transom the hull
# meets the water (px), and how sharply the curve bends.
COUNTER = (152, 1.7)


def stern_x(y):
    """The stern's exact x in pixels at pixel row `y`: the transom, the counter's curve under deck
    3, and on down under the water."""
    cut, bend = COUNTER
    x = col(EXTENT[3][1]) * TILE
    top, water = (FLOOR_ROW[3] + 1) * TILE, WATER_ROW * TILE
    if y <= top:
        return x
    if y <= water:
        return x - cut * ((y - top) / (water - top)) ** bend
    return x - cut - (y - water) * cut * bend / (water - top)       # on at the slope it met the water with


def stern_tiles_end(r):
    """The last column of hull tiles in tile row `r` under deck 3: none sticks out past the stern's
    smooth line (the game draws the sliver between them, as along the stem)."""
    return int(stern_x((r + 1) * TILE) // TILE) - 1


def stem_m(row):
    """Where the raked stem is, in metres from the bow, at tile row `row` (§5.3): the curve measured
    off the user's photo (`BOW["rake"]`), in deck heights below deck 7's floor."""
    a, b = BOW["rake"]
    # From the underside of deck 7's floor, where the forecastle's deck edge meets the stem.
    d = min(max(0.0, (row - FLOOR_ROW[7] - 1) / DECK_ROWS), a / (2 * b))   # no further aft than its turn
    return BOW["stem"][7] + (a * d - b * d * d) * DECK_PITCH / (PER_M * TILE)


def corridor_ends(deck):
    """The deck's indoor ends at the outer plating: (plating column, inward). The playable space
    stops short of them, so the ship's ends always show its outer wall (the user, 2026-11-03)."""
    fwd, aft = EXTENT[deck]
    for c, inward in ((col(fwd), 1), (col(aft) - 1, -1)):
        if covered(deck, metres(c + inward)) and indoor(deck, metres(c + inward * (STRUCTURE_COLS + 2))):
            yield c, inward


def in_structure(deck, c):
    """Is column `c` on `deck` the structure or end wall at a corridor's end, not corridor?"""
    return any(0 < (c - pc) * inward <= STRUCTURE_COLS + 1 for pc, inward in corridor_ends(deck))


def on_crew_deck(deck, m):
    """Is this spot in deck 3's crew corridor, the one part of that deck that is played?"""
    a, b = CREW_DECK["span"]
    return deck == CREW_DECK["deck"] and a <= m < b


def in_core(m):
    return any(a <= m < b for a, b in CORES.values())


def in_atrium(deck, m):
    (a, b), (lo, hi) = ATRIUM["span"], ATRIUM["decks"]
    return a <= m < b and lo <= deck <= hi


def venue_at(deck, m):
    for d, a, b, name, kind in VENUES:
        if d == deck and a <= m < b:
            return name, kind
    return None, None


def covered(deck, m):
    """Is this spot on `deck` indoors (under a ceiling), rather than an open terrace?"""
    if deck == 12:
        _, kind = venue_at(12, m)
        return in_core(m) or kind in ("venue", "crew", "cabins")
    above = EXTENT[deck + 1]
    return above[0] <= m < above[1]


def indoor(deck, m):
    """Is there a wall behind this spot (a room, a corridor, a core), rather than open air? An
    open deck under the deck above, like the promenade, is covered but not indoors."""
    if in_atrium(deck, m) or in_core(m):
        return True
    _, kind = venue_at(deck, m)
    return covered(deck, m) and kind not in ("outdoor", "terrace")


def build_layers():
    solid = [[0] * COLS for _ in range(ROWS)]
    ladders = [[0] * COLS for _ in range(ROWS)]
    back = [[0] * COLS for _ in range(ROWS)]

    def fill(layer, c0, c1, r0, r1, tile):
        for r in range(max(0, r0), min(ROWS - 1, r1) + 1):
            for c in range(max(0, c0), min(COLS - 1, c1) + 1):
                layer[r][c] = tile

    for deck in DECKS:
        fwd, aft = EXTENT[deck]
        floor = FLOOR_ROW[deck]
        c0, c1 = col(fwd), col(aft) - 1
        fill(solid, c0, c1, floor, floor, FLOOR)

        # The back wall, tinted by what is there; open sky on outdoor terraces.
        for c in range(c0, c1 + 1):
            m = metres(c)
            name, kind = venue_at(deck, m)
            look = ROOM_LOOK.get(name)
            if deck == 3 and not on_crew_deck(deck, m):
                tile = DIMWALL
            elif deck == 3:
                tile = look[0]
            elif in_atrium(deck, m):
                tile = ATRIUMWALL
            elif in_core(m):
                tile = MAHOGANY  # the stair and elevator lobbies' panelling (the user's photos)
            elif not covered(deck, m) or kind in ("outdoor", "terrace"):
                tile = 0
            elif look and name == "La Cucina" and CUCINA_FRONT[0] <= m < CUCINA_FRONT[1]:
                tile = CUCINA_WALL
            elif look:
                tile = look[0]
            else:
                tile = WALL_FOR.get(kind, BACKWALL)
            if tile:
                fill(back, c, c, floor - DECK_ROWS + 1, floor - 1, tile)
                if tile in (BACKWALL, VENUEWALL, CREWWALL, CABIN_WALL) and not look:
                    back[floor - 1][c] = WAINSCOT
            if deck == 12 and covered(12, m):
                solid[ROOF_ROW][c] = STEEL

            # The floor's surface, from the user's photos (§5.3): the cabin corridors' blue-grey
            # wave carpet, the open decks' tan non-skid paint.
            # Open to the sky wins: a corridor's carpet stops where the deck above it ends.
            if deck == 6 and in_core(m):
                solid[floor][c] = LOBBY6_CARPET  # deck 6's lobbies: purple-navy with gold (her photo)
            elif on_crew_deck(deck, m):
                solid[floor][c] = look[1]       # the crew corridor's vinyl
            elif deck > 3 and (in_core(m) or kind == "start"):
                solid[floor][c] = LOBBY_CARPET  # the lobbies' and the gangway's blue mosaic carpet
            elif deck > 3:
                if not covered(deck, m) or kind in ("outdoor", "terrace"):
                    solid[floor][c] = TEAK if deck == 11 else DECK_PAINT  # deck 11: teak (her photos)
                elif kind == "cabins":
                    solid[floor][c] = CABIN_CARPET
                elif look:
                    solid[floor][c] = look[1]
                elif deck == ATRIUM["decks"][0] and in_atrium(deck, m):
                    solid[floor][c] = ATRIUM_CARPET  # the atrium's floor: a blue-green patterned carpet

        # The deck's ends: the ship's outer shell indoors, riveted grey steel through the floor slab
        # too (the user's choice, 2026-11-03), a railing on an open terrace; decks 11 and 12 have
        # glass side walls instead (§5.3).
        for c, inward in ((c0, 1), (c1, -1)):
            if covered(deck, metres(c + inward)):
                fill(solid, c, c, floor - DECK_ROWS + 1, floor, STEEL)
            elif (deck in (11, 12) and inward == 1) or deck == 11:
                # Deck 11's and 12's fronts: their bulwark, drawn by the game, ends the deck (the user:
                # no glass rail stub there); so does the Great Outdoors' railing at deck 11's stern
                # (the user, 2026-11-07). The rail stays, solid and unseen.
                fill(solid, c, c, floor - 2, floor - 1, BALCONY_RAIL)
                # Deck 12's front, the Spinnaker balcony's: a tall glass windscreen, too tall to jump,
                # so the balcony forward of the spa below is reached only through the bridge's hatch
                # (§6.1.9).
                if deck == 12 and inward == 1:
                    fill(solid, c, c, floor - WINDSCREEN_ROWS, floor - 1, BALCONY_RAIL)
            else:
                fill(solid, c, c, floor - 2, floor - 1, GLASS_RAIL if deck >= 11 else RAILING)

        # A cabin corridor ends short of the plating: the ship's structure, steel frames, fills the
        # gap, and the corridor's end wall turns away from us at its edge.
        for c, inward in corridor_ends(deck):
            for k in range(1, STRUCTURE_COLS + 1):
                tile = FRAMES_RIB if k % 2 == 0 else FRAMES  # a frame rib every second column
                fill(solid, c + inward * k, c + inward * k, floor - DECK_ROWS + 1, floor - 1, tile)
                solid[floor][c + inward * k] = SLAB  # the deck's slab, no carpet
            end = c + inward * (STRUCTURE_COLS + 1)
            fill(solid, end, end, floor - DECK_ROWS + 1, floor - 1, END_WALL_L if inward == 1 else END_WALL_R)

        # Where an open deck meets the indoors, an outer wall with a doorway 5 tiles (80px) high.
        if 3 < deck:
            for c in range(c0 + 1, c1):
                if any(col(m) == c for m in DOOR_PASSAGES.get(deck, {})):
                    continue    # a door in a wall across the deck, built by the game
                if indoor(deck, metres(c - 1)) != indoor(deck, metres(c)):
                    wall = c if indoor(deck, metres(c)) else c - 1
                    fill(solid, wall, wall, floor - DECK_ROWS + 1, floor - 6, STEEL)

    # Deck 3's crew corridor (CREW_DECK): a bulkhead at each end, turning away from us as the cabin
    # corridors' end walls do; the rest of the deck behind them is never seen.
    a, b = CREW_DECK["span"]
    floor = FLOOR_ROW[CREW_DECK["deck"]]
    fill(solid, col(a), col(a), floor - DECK_ROWS + 1, floor - 1, END_WALL_L)
    fill(solid, col(b) - 1, col(b) - 1, floor - DECK_ROWS + 1, floor - 1, END_WALL_R)
    for c in (col(a), col(b) - 1):
        solid[floor][c] = SLAB

    # The bow's hull, seen from outside (§5.3): from the raked stem back to the block's end, from
    # under the forecastle down to the waterline, white plating (the game paints the ship's sun on
    # it). Below deck 3 the hull runs on aft, narrowing into the sea, navy under the waterline.
    fwd3, aft3 = EXTENT[3]
    # Tiles only where the stem has passed by the row's foot, so none sticks out past the smooth
    # line the game draws over the stem's edge.
    for r in range(FLOOR_ROW[7] + 1, ROWS):
        below = r - FLOOR_ROW[3]
        # The stern: the counter's curve under deck 3 (`stern_x`), on down under the water.
        end = col(BOW["block"]) - 1 if below <= 0 else stern_tiles_end(r)
        fill(solid, math.ceil(stem_x(r + 1) / TILE), end, r, r, HULL if r <= WATER_ROW + 2 else NAVY)

    # The atrium is open from its floor on deck 5 up through deck 10, and deck 12 over deck 11's pool
    # area (§5.3): their decks cross on side walks, built in the game, not floor tiles.
    lo, hi = ATRIUM["decks"]
    for deck in range(lo + 1, hi + 1):
        fill(solid, col(ATRIUM["span"][0]), col(ATRIUM["span"][1]) - 1, FLOOR_ROW[deck], FLOOR_ROW[deck], 0)
    a, b = POOL_OPENING
    fill(solid, col(a), col(b) - 1, FLOOR_ROW[12], FLOOR_ROW[12], 0)
    # The theatre's balcony, deck 7, ends in a railing over the stage; beyond it the stage's fly
    # space is open down to deck 6 (§5.3).
    fill(solid, col(STAGE), stage_end_col() - 1, FLOOR_ROW[7], FLOOR_ROW[7], 0)
    fill(back, col(STAGE), stage_end_col() - 1, FLOOR_ROW[7], FLOOR_ROW[7], THEATRE_WALL)
    fill(solid, col(STAGE) - 1, col(STAGE) - 1, FLOOR_ROW[7] - 2, FLOOR_ROW[7] - 1, BALCONY_RAIL)
    # Deck 7's stern: the open strip past deck 8's end, on the stern structure, stays (she can drop
    # onto it from deck 8's terrace), but it has no way in to the theatre's balcony: the wall there
    # is solid, no doorway (the user, 2026-11-06: maybe a secret place later, docs/progress-decisions.md, before the build log).
    wall = next(c - 1 for c in range(col(STAGE), col(EXTENT[7][1]))
                if indoor(7, metres(c - 1)) and not indoor(7, metres(c)))
    fill(solid, wall, wall, FLOOR_ROW[7] - DECK_ROWS + 1, FLOOR_ROW[7] - 1, STEEL)
    STERN_STRIP_7[:] = [(wall + 1) * TILE, col(EXTENT[7][1]) * TILE]

    # The pools, sunk into their deck: tiled sides and bottom, the water filled in by the game.
    for deck, a, b in ALL_POOLS:
        top, bottom = FLOOR_ROW[deck], FLOOR_ROW[deck] + POOL_DEPTH // TILE
        fill(solid, col(a), col(b) - 1, top, bottom - 1, 0)
        fill(solid, col(a) - 1, col(a) - 1, top, bottom, POOL_TILE)
        fill(solid, col(b), col(b), top, bottom, POOL_TILE)
        fill(solid, col(a), col(b) - 1, bottom, bottom, POOL_TILE)
        # (Deck 12's kids' pool is drawn a tile thinner, `TANK_WALL` in the ship scene: the outer half of its walls' top
        # tiles shows, at the deck's floor, the floor it is sunk into; the user, 2026-11-27.)
        if deck == 12:
            solid[top][col(a) - 1], solid[top][col(b)] = solid[top][col(a) - 2], solid[top][col(b) + 1]

    # Funnel and mast, standing on the roof.
    # (Solid but drawn by the game's shell: the navy funnel and the white mast, §5.3.)
    fill(solid, col(FUNNEL[0]), col(FUNNEL[1]) - 1, ROOF_ROW - 12, ROOF_ROW - 1, HIDDEN)
    fill(solid, col(MAST[0]) + 6, col(MAST[1]) - 7, ROOF_ROW - 14, ROOF_ROW - 1, HIDDEN)

    # A technical ladder beside the funnel housing, deck 12 up to the roof (§5.1).
    lc = funnel_ladder_col()
    solid[ROOF_ROW][lc] = LADDER_TOP
    fill(ladders, lc, lc, ROOF_ROW, FLOOR_ROW[12] - 1, LADDER)

    # The bridge's emergency hatch (§6.1.9): a ladder at its forward end up through deck 11's floor
    # to the balcony forward of the spa; shut and out of sight until the alarm (the game).
    solid[FLOOR_ROW[11]][BRIDGE_HATCH_COL] = LADDER_TOP
    fill(ladders, BRIDGE_HATCH_COL, BRIDGE_HATCH_COL, FLOOR_ROW[11], FLOOR_ROW[10] - 1, LADDER)

    return back, solid, ladders, build_exterior()


# The ship's white wall where a deck's indoors end at an open stretch of deck, as at every deck's
# end, END_WALL_M thick, a deck door through it implied: she passes behind it (the user,
# 2026-11-03, deck 7's front to the mooring deck; 2026-11-06, deck 8's small terraces at its ends,
# past the deck above; decks 9 and 10, the same). Deck 11's open ends are the pool deck's own.
# Behind the aft ones the deck's own small terrace is outdoors with no way in but the wall's: the
# ship's side stays closed while she is on it, as on deck 7's stern strip (the user, 2026-11-06).
END_WALL_M = 2.0
END_WALL_DECKS = (8, 9, 10)
END_WALL_FORE_ONLY = (11,)     # deck 11's open front meets the spa (its open stern is the Great Outdoors)
TERRACE_MIN_M = 1.0            # an open strip shorter than this is no terrace (the extents' rounding)


def end_walls():
    """(deck, first column, last column + 1) of each end wall, on the indoor side of the edge."""
    w = round(END_WALL_M * PER_M)
    a7 = col(EXTENT[8][0])
    walls = [(7, a7, a7 + w)]
    for deck in END_WALL_DECKS + END_WALL_FORE_ONLY:
        fwd, aft = EXTENT[deck]
        under = [c for c in range(col(fwd), col(aft)) if covered(deck, metres(c))]
        a, b = under[0], under[-1] + 1
        if metres(a) - fwd >= TERRACE_MIN_M:
            walls.append((deck, a, a + w))
        if aft - metres(b) >= TERRACE_MIN_M and deck not in END_WALL_FORE_ONLY:
            walls.append((deck, b - w, b))
    return walls


def in_end_wall(deck, c):
    return any(d == deck and a <= c < b for d, a, b in end_walls())


def on_stern_terrace(deck, c):
    """Past an aft end wall (decks 8-10), on deck 7's stern strip, or on deck 11's open front: out
    of sight behind the sloped plating at all times, its floor's edge too (the user, 2026-11-06)."""
    if deck == 7:
        return bool(STERN_STRIP_7) and c * TILE >= STERN_STRIP_7[0]
    if deck == 11:
        fa, fb = front_bulwark_11()
        return fa <= c * TILE < fb
    return any(d == deck and d != 7 and metres(b) > sum(EXTENT[d]) / 2 and c >= b for d, a, b in end_walls())


# Deck 7's stern strip, outside its solid wall (x from, x to): set as the solid layer is built; the
# game keeps the ship's side closed while she is on it, the deck's inside out of sight.
STERN_STRIP_7 = []


def stage_end_col():
    """Where the theatre's inside ends at the stern wall (the cut-away's last column + 1)."""
    return col(EXTENT[6][1]) - STRUCTURE_COLS - 2


def build_exterior():
    """The outer shell, a layer over everything (§5.3): every deck's indoor part and its floor's
    edge, in off-white plating. The game cuts away the deck she is on (EXT tiles); the ship's ends,
    deck 3 and the structure stay (EXT_FIXED), their edge at the cut a little shaded, their top
    outer corners rounded."""
    ext = [[0] * COLS for _ in range(ROWS)]
    for deck in DECKS:
        fwd, aft = EXTENT[deck]
        c0, c1 = col(fwd), col(aft) - 1
        floor = FLOOR_ROW[deck]
        for c in range(c0, c1 + 1):
            m = metres(c)
            shell = c in (c0, c1) and covered(deck, metres(c + (1 if c == c0 else -1)))
            # (Deck 3 stays closed but for its crew corridor, cut away while she is in it.)
            fixed = (deck == 3 and not on_crew_deck(deck, m)) or shell or in_structure(deck, c) or in_end_wall(deck, c)
            if indoor(deck, m) or fixed:
                for r in range(floor - DECK_ROWS + 1, floor):
                    ext[r][c] = EXT_FIXED if fixed else EXT
            ext[floor][c] = EXT_FIXED_SLAB if fixed or on_stern_terrace(deck, c) else EXT_SLAB
        # (The cut's edges are shaded by the game now, a soft shadow inside the opening.)
        # (No rounded corner tiles, nor a line along each deck's floor: the user, 2026-11-03; they
        # read as stray marks on the plating.)
    return ext


# --- The outer shell's details (§5.3, the user's photo of the whole ship) ---------------------------

GLASS_DARK = "#323353"
GLASS = "#484a77"
FRAME = "#9babb2"


PORTHOLE_PITCH = 160
PORTHOLE_R = 12      # the round windows: 24 px across (the user, 2026-11-03)

# The hull's windows, after the user's side photo and videos (2026-11-07), metres from the bow: a few
# tiny portholes on deck 3, one row of round portholes on deck 4, two-pane cabin windows in runs on
# deck 5, and the stern block's rows (decks 4-7).
HULL_WINDOWS = {
    "deck3": (163, 216, 2.5),                       # from, to, every (m): tiny portholes
    "deck4": (60, 240, 2.5),                        # round portholes
    "deck5": [(108, 142, 3.0), (145, 180, 2.5)],    # two-pane cabin windows, in runs
}
STERN_BLOCK = (231, 250.6)                          # the stern's own rows of windows, decks 4-7
# The forward block, after the user's side photo (2026-11-07): single cabin windows in a grid, its
# columns in line deck over deck, by deck (from, to); where each deck's balconies start; the bridge's
# dark band of windows over the bridge; deck 5's dark rounded windows in the sun livery. (Bands of
# windows under white "eyelid" hoods were tried at the front of decks 8-9: they are the front face's,
# seen in the photo's perspective, not the side's: the user.)
# (Decks 8-10: half their grid gave way to the balcony rows, run on forward, still stepped: the user,
# 2026-11-07. The rows started at 104, 91 and 84 m.)
FORWARD_GRID = {10: (44, 61.5), 9: (44, 65), 8: (44, 72), 7: (46, 99), 6: (46, 99)}
GRID_ORIGIN, GRID_PITCH = 44.0, 3.4
BALCONY_FROM = {8: 72.9, 9: 66.1, 10: 62.7}
DECK5_OVALS = (58, 95, 3.2)
# Decks 11 and 12 (the user's photo): long bands of tall windows with white mullions, in runs by the
# rooms behind them (metres); the open decks between stay open. The name board under the funnel.
TOP_BANDS = {
    11: [(40, 73), (83, 101), (161, 193), (203, 209)],
    12: [(45, 57), (83, 101), (165, 173), (175, 181), (183, 193), (203, 207), (209, 213)],
}
NAME_BOARD = (182.5, 193.5)                         # on the aft part of the funnel's white base (our funnel stands 168-196 m)
# (They stop short of the stern's fixed plating, from 251 m, so none straddles its edge.)
CURTAIN = "#b9b2a3"
FRAME_WHITE = "#f4f4f4"
END_COVER = 32       # px of wall the game draws over her at each end of a cut-away deck


def shell_rooms():
    """Stretches of a deck's outer shell cut away on their own (the user, 2026-11-06): the bridge on
    deck 10, out of sight from the corridor, and cut open, the rest of the deck closed, while she is
    on it."""
    return [{"key": "10:bridge", "deck": 10, "x0": col(EXTENT[10][0]) * TILE, "x1": col(BRIDGE_WALL_M) * TILE},
            {"key": "11:spa", "deck": 11, "x0": front_bulwark_11()[1], "x1": col(SPA_WALL_M) * TILE}]


def front_bulwark_11():
    """Deck 11's open front, (x from, x to): up to the ship's wall before the spa."""
    a = next(wa for d, wa, wb in end_walls() if d == 11)
    return col(EXTENT[11][0]) * TILE, a * TILE


def front_bulwark_12():
    """Deck 12's open front, the Spinnaker's balcony (x from, x to): up to the lounge's wall."""
    _, a, _, _, _ = next(v for v in VENUES if v[0] == 12 and v[3] == "Spinnaker Lounge")
    return col(EXTENT[12][0]) * TILE, col(a) * TILE


def on_front_bulwark(deck, x):
    """Is pixel x on deck 11's or 12's open front, whose bulwark the game draws in front of her?"""
    fa, fb = {11: front_bulwark_11, 12: front_bulwark_12}.get(deck, lambda: (0, 0))()
    return fa <= x < fb


def glass_walls_11(kind="outdoor"):
    """Deck 11's pool deck, (x from, x to) each run: glass walls all along it, from the deck up to
    deck 12's floor (the user's photo from deck 12, 2026-11-07). With kind "terrace", the Great
    Outdoors' runs: railings there (the user). Both on the far side, behind everything on the deck."""
    runs, start = [], None
    fwd, aft = EXTENT[11]
    for c in range(col(fwd), col(aft) + 1):
        m = metres(c)
        open_ = c < col(aft) and venue_at(11, m)[1] == kind and not in_core(m) and not on_front_bulwark(11, c * TILE)
        if open_ and start is None:
            start = c
        if not open_ and start is not None:
            runs.append((start * TILE, c * TILE))
            start = None
    return runs


# Deck 12's tall glass wall (the user, 2026-12-14, from the photo of the deck): how tall, and how far apart its posts stand, in line with
# deck 11's under them (a mullion between every two).
GLASS_WALL_12 = {"height": 96, "bay": 96, "venues": ("Kids' pool", "Sun deck", "Sports court, shuffleboard, golf nets")}


def glass_walls_12():
    """Deck 12's tall glass wall, (x from, x to) each run: by the kids' pool and along the sun deck and the court. (Not the aft
    terrace: an open rail there on the ship. The Spinnaker's balcony has its own windscreen, in front of her.)"""
    runs = []
    for deck, a, b, name, _ in sorted(VENUES):
        if deck == 12 and name in GLASS_WALL_12["venues"]:
            xa, xb = col(a) * TILE, col(b) * TILE
            if runs and runs[-1][1] == xa:
                runs[-1] = (runs[-1][0], xb)
            else:
                runs.append((xa, xb))
    return runs


def shell_owner(deck, c):
    """Whose cut-away a shell tile of `deck` at column `c` follows: its deck's, or a room's."""
    return next((r["key"] for r in shell_rooms() if r["deck"] == deck and r["x0"] <= c * TILE < r["x1"]), deck)


# Each balcony drawn on the shell, (deck, x of its forward partition): the outside route's floors and
# partitions (tools/build_world.py). The partitions' height over the balcony's floor.
BALCONY_UNITS = []
PARTITION_H = 116          # to the recess's ceiling


def line_units(units, unit=125):
    """The balconies whose forward partition is folded open for a washing line (population `LINES`): (deck, x) -> the
    line's id and laundry. The partition nearest the line's metre that has a balcony forward of it (the world builder's
    rule, tools/build_world.py, reads this)."""
    from population import LINES
    units = set(units)
    out = {}
    for lid, (deck, m, look) in LINES.items():
        ux = min((u for d, u in units if d == deck and (deck, u - unit) in units), key=lambda u: abs(u + 3 - exact_x(m)))
        out[(deck, ux)] = (lid, look)
    return out
BALCONY_RAIL_H = 32        # the front's rail over the balcony's floor


def shell_details(ext, solid):
    """What is on the outside of the shell, as shapes for the game to draw over it: each listed
    under the deck whose wall it is on (it fades with that deck's cut-away) or under "fixed".
    Portholes along the lower hull, square windows on the cabin decks, balconies higher up, big
    windows on the public rooms, the bridge's window band, the open decks' bulwark and windscreen,
    and on top the roof's edge, the funnel, the mast and the radar domes."""
    out = {}
    BALCONY_UNITS.clear()

    def put(owner, shape):
        out.setdefault(str(owner), []).append(shape)

    def owner_at(c, r, deck):
        t = ext[r][c] if 0 <= r < ROWS and 0 <= c < COLS else 0
        if t in EXT_CUT:
            return shell_owner(deck, c)
        return "fixed" if t else None

    def rect(owner, x, y, w, h, colour, alpha=None):
        shape = ["r", round(x), round(y), round(w), round(h), colour] + ([alpha] if alpha is not None else [])
        put(owner, shape)
        return owner, shape

    partition_shapes = {}       # (deck, x): a balcony's partition and its fin, as drawn (taken out again for a line)

    def span_owner(x0, x1, r, deck):
        """Whose wall a detail from x0 to x1 is on, or None if it would straddle the edge of the cut
        or sit within END_COVER of it, where the game draws the wall over her as she reaches it."""
        owners = {owner_at(c, r, deck) for c in range((x0 - END_COVER) // TILE, (x1 + END_COVER) // TILE + 1)}
        return owners.pop() if len(owners) == 1 else None

    def plain(x, y):
        """The forward hull, below deck 7, is plain plating with the livery: no windows."""
        return x < x_of(HULL_PLAIN_TO) and y > FLOOR_ROW[7] * TILE

    def window(deck, x, y, w, h):
        owner = span_owner(x - 1, x + w + 1, y // TILE, deck)
        if owner is None or plain(x, y):
            return
        rect(owner, x - 1, y - 1, w + 2, h + 2, FRAME)
        rect(owner, x, y, w, h, GLASS_DARK)
        rect(owner, x + 1, y + 1, max(1, w // 3), 1, "#8fd3ff")

    def porthole(owner, x, y, r):
        put(owner, ["c", x, y, r, FRAME])
        put(owner, ["c", x, y, r - 2, GLASS_DARK])
        rect(owner, x - r // 2, y - r // 2, max(1, r // 4), 1, "#8fd3ff")

    def cabin_window(deck, cx, cy, w, h):
        """A cabin's window (the user's videos): two panes side by side in a white frame with
        rounded corners, white curtains drawn back inside each pane."""
        x, y = round(cx - w / 2), round(cy - h / 2)
        owner = span_owner(x - 1, x + w + 1, cy // TILE, deck)
        if owner is None or plain(x, y):
            return
        rect(owner, x + 1, y, w - 2, h, FRAME)
        rect(owner, x, y + 1, w, h - 2, FRAME)
        rect(owner, x + 1, y + 1, w - 2, h - 2, FRAME_WHITE)
        rect(owner, x + 3, y + 3, w - 6, h - 6, GLASS_DARK)
        rect(owner, round(cx) - 1, y + 3, 2, h - 6, FRAME_WHITE)       # between the panes
        side = max(2, (w - 6) // 10)
        for a in (x + 3, round(cx) + 1):
            pane = round(cx) - 1 - (x + 3)
            rect(owner, a, y + 3, side, h - 6, CURTAIN)
            rect(owner, a + pane - side, y + 3, side, h - 6, CURTAIN)
            rect(owner, a + side + 1, y + 4, 1, max(1, (h - 6) // 3), "#8fd3ff")

    def run(deck, a, b, every):
        """x of each window along a run from `a` to `b` metres, every `every` metres."""
        n = int((b - a) // every)
        return [exact_x(a + every * (i + 0.5)) for i in range(n)]

    # The hull, after the user's side photo and videos (2026-11-07): low on it, deck 3's few tiny
    # portholes; then deck 4's row of round portholes, all along; deck 5's cabin windows in runs. No
    # windows below deck 3 (there were rows of them, the real hull has none).
    y3 = floor_y(3) - 72
    for x in run(3, *HULL_WINDOWS["deck3"]):
        own = span_owner(x - 6, x + 6, y3 // TILE, 3)      # (the crew corridor's fade with its cut-away)
        if own is not None and not plain(x, y3):
            porthole(own, x, y3, 6)
    y4 = floor_y(4) - 72
    for x in run(4, *HULL_WINDOWS["deck4"]):
        own = span_owner(x - PORTHOLE_R, x + PORTHOLE_R, y4 // TILE, 4)
        if own is not None and not plain(x, y4) and not (x_of(60) <= x <= x_of(66)):   # the gangway's door
            porthole(own, x, y4, PORTHOLE_R)
    for a, b, every in HULL_WINDOWS["deck5"]:
        for x in run(5, a, b, every):
            cabin_window(5, x, floor_y(5) - 70, 52, 46)
    # The stern block (decks 4-7, aft of the lifeboats): wide windows low down on deck 4, cabin
    # windows on deck 5, smaller ones on deck 6, and one long dark band on deck 7.
    sa, sb = STERN_BLOCK
    for x in run(4, sa + 9.2, sb, 3.1):         # (moved aft, clear of the last porthole: the user)
        own = span_owner(x - 66, x + 66, y4 // TILE, 4)
        if own is not None:
            rect(own, x - 66, y4 - 15, 132, 30, FRAME)
            rect(own, x - 64, y4 - 13, 128, 26, GLASS_DARK)
            rect(own, x - 60, y4 - 11, 30, 1, "#8fd3ff")
    for x in run(5, sa, sb, 2.1):
        cabin_window(5, x, floor_y(5) - 70, 54, 46)
    for x in run(6, sa + 3, sb, 2.1):
        cabin_window(6, x, floor_y(6) - 72, 40, 34)
    # The forward block (FORWARD_GRID): the grid of cabin windows, the bridge's band, deck 5's dark
    # rounded windows.
    for deck, (a, b) in FORWARD_GRID.items():
        k0 = int((a - GRID_ORIGIN) // GRID_PITCH)
        for k in range(k0, int((b - GRID_ORIGIN) / GRID_PITCH) + 1):
            m = GRID_ORIGIN + k * GRID_PITCH
            if a <= m <= b:
                cabin_window(deck, exact_x(m), floor_y(deck) - 72, 46, 40)
    yb = floor_y(10) - 104
    x = col(EXTENT[10][0]) * TILE
    while x + 48 <= exact_x(BRIDGE_WALL_M):
        own = owner_at((x + 24) // TILE, yb // TILE, 10)     # on the bridge's side or the deck's: one band
        if own is not None:
            rect(own, x, yb, 48, 30, GLASS_DARK)
            rect(own, x, yb + 1, 48, 1, "#4d65b4")
            rect(own, x, yb, 2, 30, FRAME)
        x += 48
    y5 = floor_y(5) - 70
    for x in run(5, *DECK5_OVALS):
        own = span_owner(x - 22, x + 22, y5 // TILE, 5)
        if own is not None and not plain(x, y5):
            rect(own, x - 20, y5 - 12, 40, 24, FRAME)
            rect(own, x - 22, y5 - 10, 44, 20, FRAME)
            rect(own, x - 18, y5 - 10, 36, 20, GLASS_DARK)
            rect(own, x - 20, y5 - 8, 40, 16, GLASS_DARK)
    # Decks 11 and 12 (TOP_BANDS): tall dark panes between white mullions, a white sill and head.
    for deck, runs in TOP_BANDS.items():
        top, h = floor_y(deck) - 110, 76
        for a, b in runs:
            for x in range(exact_x(a), exact_x(b) - 39, 40):
                own = span_owner(x, x + 40, (top + h // 2) // TILE, deck)
                if own is None:
                    continue
                rect(own, x, top - 3, 40, h + 6, FRAME_WHITE)
                rect(own, x + 3, top, 37, h, GLASS_DARK)
                rect(own, x + 3, top + h // 3, 37, 1, "#484a77")
                rect(own, x + 7, top + 4, 2, h // 2, "#4d65b4")
    y7 = floor_y(7) - 84
    a7, b7 = exact_x(sa + 13), exact_x(sb)
    own7 = span_owner(a7, b7, y7 // TILE, 7)
    if own7 is not None:
        rect(own7, a7, y7, b7 - a7, 40, FRAME)
        rect(own7, a7 + 2, y7 + 2, b7 - a7 - 4, 36, GLASS_DARK)
        for x in range(a7 + 48, b7 - 8, 48):
            rect(own7, x, y7 + 2, 2, 36, FRAME_WHITE)
    # The dark navy band along the waterline.
    w0, w1 = round(stem_x(WATER_ROW)), int(stern_x(WATER_ROW * TILE))
    rect("fixed", w0, WATER_ROW * TILE - 14, w1 - w0, 14, "#1d2b53")
    for y in range(WATER_ROW * TILE - 14, WATER_ROW * TILE):       # and on along the counter's curve
        rect("fixed", w1, y, int(stern_x(y + 0.5)) - w1, 1, "#1d2b53")

    for deck in PLAYABLE:
        fwd, aft = EXTENT[deck]
        floor = FLOOR_ROW[deck] * TILE
        mid_row = FLOOR_ROW[deck] - 4
        x0, x1 = col(fwd) * TILE, col(aft) * TILE
        # Square windows, balconies and big windows, laid out on fixed spacings from the bow so the
        # rows line up deck over deck.
        # Decks 4 and 5, and the stern block, have their windows above, after the user's photo and
        # videos (2026-11-07).
        if deck in (4, 5):
            continue
        prom_a, prom_b = PROMENADE["span"]
        open_a, open_b = PROMENADE["enclosed"][0][1], PROMENADE["enclosed"][-1][0]
        doors = [x_of(m) for m in PROMENADE["doors"]]
        for unit, style in ((96, "square"), (125, "balcony"), (64, "venue"), (48, "bridge"), (192, "promenade")):
            for x in range(x0 - x0 % unit, x1, unit):
                c = (x + unit // 2) // TILE
                if not (x0 <= x and x + unit <= x1):
                    continue
                if deck in (6, 7) and metres(c) >= STERN_BLOCK[0] - 2:
                    continue                         # the stern block's own windows
                if deck >= 11:
                    continue                         # decks 11-12: their bands of windows (TOP_BANDS)
                own = owner_at(c, mid_row, deck)
                if own is None:
                    continue
                _, kind = venue_at(deck, metres(c))
                # From outside the hull's side has windows all along, whatever lies behind it: by
                # the stair cores and the atrium, the deck's usual ones.
                if in_core(metres(c)) or in_atrium(deck, metres(c)) or kind is None:
                    kind = "cabins" if deck in (4, 5, 8, 9, 10) else "venue"
                balcony = kind == "cabins" and deck >= 8 and metres(c) >= BALCONY_FROM[deck]
                # Forward of them, the forward block's grid, eyelids and bridge band (above).
                if 6 <= deck <= 10 and metres(c) < BALCONY_FROM.get(deck, 100):
                    continue
                want = ("balcony" if balcony else "square") if kind == "cabins" else \
                       "bridge" if kind == "crew" and deck == 10 else "venue" if kind == "venue" else None
                # Along the promenade (the user, 2026-11-03): its wall has only a few windows, clear
                # of the doors, and deck 7 has none where the boats hang in front of it.
                if deck == PROMENADE["deck"] + 1 and prom_a <= metres(c) < prom_b:
                    continue
                if deck == PROMENADE["deck"] and prom_a <= metres(c) < prom_b:
                    continue                 # the promenade's recess has its own back wall (the game)
                if want != style:
                    continue
                if deck == 5:
                    continue
                if style == "square":
                    # A cabin's pair of windows, both or neither.
                    if span_owner(x + 29, x + 68, (floor - 76) // TILE, deck) is not None:
                        window(deck, x + 30, floor - 76, 11, 9)
                        window(deck, x + 56, floor - 76, 11, 9)
                elif style in ("venue", "promenade"):
                    window(deck, x + unit // 2 - 20, floor - 94, 40, 30)
                elif span_owner(x, x + unit, mid_row, deck) is None:
                    continue
                elif style == "bridge":
                    rect(own, x, floor - 104, unit, 22, GLASS_DARK)
                    rect(own, x, floor - 103, unit, 1, "#4d65b4")
                else:
                    # A balcony, after the user's photo and videos (2026-11-07), about 2.6 m: in its
                    # shaded recess the cabin's dark glass door under the balcony's white ceiling
                    # edge; its front pale blue glass reflecting the sky, a white rail on top; a
                    # white partition from the next one.
                    rect(own, x, floor - 116, unit, 108, "#5d6f86")
                    rect(own, x + 14, floor - 104, unit - 26, 60, GLASS_DARK)
                    rect(own, x + 16, floor - 102, 3, 56, "#4d65b4")
                    rect(own, x, floor - 116, unit, 5, "#f4f4f4")
                    rect(own, x, floor - 111, unit, 1, "#c7dcd0")
                    rect(own, x, floor - 110, unit, 3, "#506178")     # the slab's shade on the back wall (step 11)
                    rect(own, x, floor - 107, unit, 2, "#566880")
                    # (The front: a rail at the height of every other railing on the ship, 32 px, her waist; it was
                    # 50, at her eyes: the user, 2026-11-25, docs/balconies-remake-log.md.)
                    rect(own, x + 6, floor - BALCONY_RAIL_H + 2, unit - 6, BALCONY_RAIL_H - 10, "#a3c4d4")
                    rect(own, x + 6, floor - BALCONY_RAIL_H + 10, unit - 6, 1, "#c7e4ef")
                    rect(own, x + 6, floor - BALCONY_RAIL_H, unit - 6, 3, "#f4f4f4")
                    for post in range(x + 6 + 29, x + unit, 30):
                        rect(own, post, floor - BALCONY_RAIL_H + 3, 1, BALCONY_RAIL_H - 11, "#dfeaee")
                    # The partition: a panel seen edge on, from the floor to the ceiling (it stopped at 88 px, a
                    # post with open air over it that did not read as a wall); the way past it is outside the
                    # rail, round its outer edge. The game's outside route reads the units.
                    mine = partition_shapes[(deck, x)] = []
                    mine.append(rect(own, x, floor - PARTITION_H, 6, PARTITION_H - 8, "#f4f4f4"))
                    mine.append(rect(own, x + 5, floor - PARTITION_H + 6, 1, PARTITION_H - 14, "#c7dcd0"))
                    # Its fin runs on up the slab's face to the balcony over it (where there is one): one white post
                    # deck over deck, the hold for her climb between the decks.
                    # **Each part of it is its own deck's:** the deck above is cut open down to 16 px under its floor,
                    # and what of the fin lies in that (8 px over the floor above, 16 under it) goes with that deck's
                    # side; the 12 px under it with this one's. (All of it this deck's, it stood as white stubs along
                    # the floor of the corridor above: the user, 2026-11-25.)
                    if deck < 10 and metres(c) >= BALCONY_FROM[deck + 1]:
                        top, split = floor - PARTITION_H - 36, floor - 144 + 16
                        up = owner_at(c, mid_row - 144 // TILE, deck + 1) or own
                        for o, y0, y1 in ((up, top, split), (own, split, floor - PARTITION_H)):
                            mine.append(rect(o, x, y0, 6, y1 - y0, "#f4f4f4"))
                            mine.append(rect(o, x + 5, y0, 1, y1 - y0, "#c7dcd0"))
                            mine.append(rect(o, x - 1, max(y0, top + 8), 1, y1 - max(y0, top + 8), "#dfe3e6"))
                    BALCONY_UNITS.append((deck, x))
        # The open decks up top: a white bulwark with a glass windscreen above it, all along (deck
        # 12, and deck 11's Great Outdoors; its pool deck has tall glass walls, built by the game:
        # glass_walls_11()).
        if deck >= 11:
            walled = glass_walls_11() + glass_walls_11("terrace") if deck == 11 else glass_walls_12() if deck == 12 else []
            for x in range(x0, x1, TILE):
                m = metres(x // TILE)
                _, kind = venue_at(deck, m)
                if indoor(deck, m) or in_core(m) or on_front_bulwark(deck, x) or any(a <= x < b for a, b in walled):
                    continue
                rect(deck, x, floor - 24, TILE, 24, "#e8eaec")
                # (Its glass see-through, as the forward terrace's (0.45, the `bulwark` the game draws): solid, whatever stood
                # behind it showed only over its top, the people's hair, a palm's fronds; the user, 2026-11-27.)
                rect(deck, x, floor - 48, TILE, 24, "#bfe6f5", 0.45)
                rect(deck, x, floor - 50, TILE, 2, "#cd683d")
            for x in range(x0, x1, 48):
                if not indoor(deck, metres(x // TILE)) and not in_core(metres(x // TILE)) and not on_front_bulwark(deck, x)                         and not any(a <= x < b for a, b in walled):
                    rect(deck, x, floor - 50, 2, 26, "#e8eaec")

    # Deck 12's tall glass wall on our side too, as on the far one: white posts and mullions, a beam along the top, a low white sill.
    top, bay = floor_y(12) - GLASS_WALL_12["height"], GLASS_WALL_12["bay"]
    for a, b in glass_walls_12():
        w, foot = b - a, floor_y(12) - 6
        rect(12, a, top + 6, w, foot - top - 6, "#bfe6f5", 0.3)
        rect(12, a, foot, w, 6, "#e8eaec")
        rect(12, a, foot - 1, w, 1, "#c7dcd0")
        for x in range(a, b, bay // 2):
            thick = 4 if (x - a) % bay == 0 else 2
            rect(12, x, top + 6, thick, foot - top - 6, "#e8eaec")
            rect(12, x + thick - 1, top + 6, 1, foot - top - 6, "#c7dcd0")
        rect(12, a, top, w, 6, "#e8eaec")
        rect(12, a, top, w, 1, "#ffffff")
        rect(12, a, top + 5, w, 1, "#c7dcd0")

    # On top: the roof's white edge, the navy funnel with its dark grille, the white mast, the domes.
    roof = ROOF_ROW * TILE
    for c in range(COLS):
        if solid[ROOF_ROW][c] == STEEL:
            rect("fixed", c * TILE, roof, TILE, TILE, "#e8eaec")
    # (The funnel is the game's to draw: a `funnel` object, its lattice, logo and smoke.)
    # The angled radar mast on the Spinnaker Lounge's roof (the user's photos): a white beam rising
    # aft from a broad foot, a platform with small antennas on its forward side, the dark radar
    # scanner near the top, a thin yard with antennas at its tip.
    r0 = exact_x(RADAR_MAST)
    def P(*pts):
        put("fixed", ["p", [[r0 + x, roof - y] for x, y in pts], "#e8eaec"])
    P((0, 0), (190, 0), (300, 250), (262, 262))
    P((262, 262), (300, 250), (318, 276), (290, 282))
    put("fixed", ["p", [[r0 + 150, roof], [r0 + 190, roof], [r0 + 300, roof - 250], [r0 + 292, roof - 253]], "#d5dade"])
    rect("fixed", r0 - 70, roof - 128, 190, 8, "#e8eaec")             # the forward platform
    rect("fixed", r0 - 70, roof - 121, 190, 2, "#c7dcd0")
    for x, h in ((-60, 22), (-30, 30), (0, 18), (40, 26)):              # its antennas and a small dish
        rect("fixed", r0 + x, roof - 128 - h, 3, h, "#e8eaec")
    put("fixed", ["c", r0 + 80, roof - 140, 9, "#e8eaec"])
    rect("fixed", r0 + 150, roof - 196, 150, 8, "#c7cdd2")             # the radar scanner (light grey: the user)
    rect("fixed", r0 + 222, roof - 188, 6, 14, "#9babb2")
    put("fixed", ["p", [[r0 + 300, roof - 270], [r0 + 306, roof - 274], [r0 + 400, roof - 352], [r0 + 394, roof - 356]], "#e8eaec"])
    for k in range(4):                                                  # the yard's antennas
        x = r0 + 320 + k * 24
        y = roof - 288 - k * 20
        rect("fixed", x, y - 22, 2, 22, "#e8eaec")
    ma, mb = x_of(MAST[0]), x_of(MAST[1])
    mc = (ma + mb) / 2
    put("fixed", ["p", [[mc - 22, roof], [mc + 22, roof], [mc + 5, roof - 14 * TILE], [mc - 5, roof - 14 * TILE]], "#e8eaec"])
    rect("fixed", mc - 34, roof - 10 * TILE, 68, 6, "#e8eaec")
    # The radar domes on Champs Bar's roof (they stood over the open sun deck, on nothing, until deck
    # 12 was furnished, 2026-11-07).
    for m in (86, 93, 100):
        rect("fixed", x_of(m) - 4, roof - 26, 8, 26, "#c7dcd0")
        put("fixed", ["c", x_of(m), roof - 40, 18, "#e8eaec"])
        put("fixed", ["c", x_of(m) + 5, roof - 45, 6, "#ffffff"])
    # Two balconies made one for a washing line (the user, 2026-12-10: "It has to look like normal balcony windows"): their
    # partition and its fin taken out again, so the recess's own rows (its wall, its ceiling's edge and shade, drawn the
    # balcony's whole width) run on across the gap, and the front's glass and rail run on over it too.
    for (deck, x) in line_units(BALCONY_UNITS):
        floor = FLOOR_ROW[deck] * TILE
        own = None
        for owner, shape in partition_shapes.pop((deck, x)):
            out[str(owner)].remove(shape)
            own = own or owner
        rect(own, x, floor - BALCONY_RAIL_H + 2, 6, BALCONY_RAIL_H - 10, "#a3c4d4")
        rect(own, x, floor - BALCONY_RAIL_H + 10, 6, 1, "#c7e4ef")
        rect(own, x, floor - BALCONY_RAIL_H, 6, 3, "#f4f4f4")
    return out


def shell_slopes():
    """Where the shell slopes across a deck's step back (§5.3): from the deck's own end at its floor
    to where the deck above ends, at the top of its band. The game draws these, fading with the
    deck."""
    slopes = []
    for deck in DECKS[:-1]:
        floor_end, top_end = EXTENT[deck], EXTENT[deck + 1]
        for end, i, sign in (("fwd", 0, 1), ("aft", 1, -1)):
            foot = FRONT_WALL.get(deck, floor_end[i]) if end == "fwd" else floor_end[i]
            step = (top_end[i] - foot) * sign
            if 0 < step <= SLOPE_MAX:
                slopes.append({"deck": deck, "end": end, "x0": col(foot) * TILE, "x1": col(top_end[i]) * TILE,
                               "yTop": (FLOOR_ROW[deck] - DECK_ROWS + 1) * TILE, "yFloor": FLOOR_ROW[deck] * TILE})
    return slopes


def point(name, obj_type, x, y, props=None):
    obj = {"id": 0, "name": name, "type": obj_type, "x": x, "y": y, "width": 0, "height": 0,
           "rotation": 0, "visible": True, "point": True}
    if props:
        obj["properties"] = props
    return obj


def prop(name, value, kind="string"):
    return {"name": name, "type": kind, "value": value}


def area(name, obj_type, x, y, width, height, props=None):
    obj = {"id": 0, "name": name, "type": obj_type, "x": x, "y": y, "width": width, "height": height,
           "rotation": 0, "visible": True}
    if props:
        obj["properties"] = props
    return obj


def build_objects():
    objs = []

    def add(obj):
        obj["id"] = len(objs) + 1
        objs.append(obj)

    # The start: deck 3's crew corridor, at her cabin's door (the user, 2026-11-14; it was the
    # gangway lobby on deck 4, forward, by the forward stairs: §5.3).
    crew = CREW_DECK["deck"]
    add(point("crew", "spawn", exact_x(CREW_DECK["cabin"]), floor_y(crew)))

    # Named places to start at, for testing: ?at=<name> (README).
    add(point("crew", "place", exact_x(CREW_DECK["cabin"]), floor_y(crew)))
    add(point("medical", "place", exact_x(CREW_DECK["medical"]), floor_y(crew)))
    for name, deck, m in [("gangway", 4, 67), ("deck4", 4, 49), ("deck4-aft", 4, 112), ("deck5", 5, 50), ("pool", 11, 118.4), ("deck12", 12, 113), ("atrium", 7, 80), ("atrium-floor", 5, 82.7), ("guest5", 5, 98.4),
                          ("library", 6, 160), ("bar", 6, 112), ("theatre", 6, 215), ("bridge", 10, 37), ("officers10", 10, 72), ("deck9-end", 9, 240),
                          ("buffet", 11, 170), ("diner", 11, 220), ("spa", 11, 34), ("gym", 11, 88), ("bow", 7, 12), ("stern", 9, 247), ("housekeeping", 9, 117), ("deck9-aft", 9, 134), ("steward", 9, 177.4),
                          ("spinnaker", 12, 52), ("champs", 12, 92), ("court", 12, 150), ("sushi", 12, 178),
                          ("bistro", 12, 205), ("wake4", 4, 246.5), ("hall8", 8, 188), ("hall10", 10, 116), ("hall9a", 9, 204),
                          # (`atrium-stairs`: at the foot of the atrium's double staircase, between its newels, facing aft: ↑.)
                          ("atrium-stairs", 5, 92.3)]:
        add(point(name, "place", x_of(m), floor_y(deck)))
    add(point("promenade", "place", x_of(160), floor_y(6), [prop("route", "promenade")]))
    # Region 7's: the balcony of deck 9's balcony cabin, the boat walkway by its station locker.
    add(point("balcony", "place", 7839, floor_y(9), [prop("route", "promenade")]))
    # Step 4a's first gags, to try each (2026-11-18): aft of deck 9's swinging door (13a: walk forward
    # at it), forward of deck 10's trays (3: run aft onto them), aft of the pool's wet patch and its
    # deck chair (7b: walk forward past the chair onto the patch), and on the balcony with deck 9's
    # second rail gull (20: stand by it); 2 m forward of deck 9's "Do Not Disturb" door (23: E at it).
    for name, deck, m in [("door9", 9, 163), ("trays10", 10, 126), ("wet", 11, 156), ("sprinkler9", 9, 144), ("dnd9", 9, 166)]:
        add(point(name, "place", x_of(m), floor_y(deck)))
    add(point("gull9", "place", 8660, floor_y(9), [prop("route", "promenade")]))
    # (24: deck 8's balcony aft of the sunbather's: vault the partition forward onto it.)
    add(point("occupied8", "place", 9310, floor_y(8), [prop("route", "promenade")]))
    # (Part 11's row 79 on deck 9: two balconies forward of the gull at 88.1 m; on the balcony forward of the card players'
    # (107.1 to 109.7 m): the user, 2026-12-12.)
    add(point("gull9fwd", "place", 4540, floor_y(9), [prop("route", "promenade")]))
    add(point("cards9", "place", 5560, floor_y(9), [prop("route", "promenade")]))
    # (Part 11's row 79 on deck 10, 10AQ and 10AR: two balconies aft of the gull at 85.6 m; aft of the washing line at 99.4 m, on
    # its own double balcony: the user, 2026-12-13.)
    add(point("gull10", "place", 4815, floor_y(10), [prop("route", "promenade")]))
    # (`lockout10`: deck 10 aft, on the balcony of the guest locked out, 1.4 m forward of him; 10BD, 2026-12-14.)
    add(point("lockout10", "place", 11772, floor_y(10), [prop("route", "promenade")]))
    # (`balc10`: deck 10's balcony row midships, on the last balcony before the couple at breakfast (178.8 m), 2026-12-14.)
    add(point("balc10", "place", 8940, floor_y(10), [prop("route", "promenade")]))
    add(point("line10", "place", 5345, floor_y(10), [prop("route", "promenade")]))
    # (Deck 8's first balcony of all, aft of its painting on the easel (`pic_balcony`, 74.17 m): the user, 2026-12-02.)
    add(point("easel8", "place", 4100, floor_y(8), [prop("route", "promenade")]))
    # (The lighting booth, just inside its door, wherever it stands: 241.65 m since 2026-12-05. On the catwalk itself, 341 px aft of
    # the door, until 2026-12-14: that is past the bar of lamps.)
    add(point("catwalk", "place", exact_x(241.65) + 24, floor_y(7), [prop("route", "lighting")]))
    # (His sleep mask, 14: deck 10's first balcony, aft of its long lounger; the mask is there after the table scene.)
    add(point("mask10", "place", 3610, floor_y(10), [prop("route", "promenade")]))
    # (17: deck 11's spa, between the sauna's aft door and the salon's wall, the steam's way.)
    add(point("steam11", "place", exact_x(50.2), floor_y(11)))   # (in the sauna, forward of its stove: the steam rises from its coals)
    # (7a: deck 11, forward of the wet patch: walk aft onto it, the chair comes at her head on.)
    add(point("wet7a", "place", exact_x(148.5), floor_y(11)))
    # (The soft serve machine, deck 11's Great Outdoors: a cone to carry forward to the pool's gulls.)
    add(point("icecream", "place", exact_x(215.4), floor_y(11), [prop("passed", "cp_garden")]))
    add(point("walkway", "place", x_of(131), floor_y(7), [prop("route", "promenade")]))
    # Inside the reading nook behind the Library's bookcase (deck 6; its room's x0 9512, by its armchair): with
    # `&did=books_all,nook` it is open (the user, 2026-11-22).
    add(point("nook", "place", 9512 + 150, floor_y(6), [prop("route", "nook")]))
    # Inside the laundry (deck 4; its door at 5837, the room's x0 5778), by its washers, facing its cart (the user,
    # 2026-11-24, its redecoration: the corridor's hazards stand between it and every other start).
    add(point("laundry", "place", 5778 + 120, floor_y(4), [prop("route", "laundry")]))
    # (§3 1.3, 2026-11-19: a start by each hazard whose gags had none: the casino's slots, 1, run aft
    # onto a spill; the kid's jet, 11a/11b, `&did=bb5`, at the pool attendant's hut (his checkpoint), walk aft at him; the stage's swinging light,
    # 12a/12b, `&did=bb3`, walk aft under it; the towel stack, 18, aft of it (forward of it the darting vacuum comes first), run forward past it; the drill's boat,
    # 15, run aft at it once it is hoisted.)
    # (`guitar6`: deck 6, the Windjammer, 5.2 m forward of the blues guitarist (part 11's third round, step 5): walk
    # aft at him, his solo's blast on its clock.)
    # (`auction7`: deck 7's midship lobby by the lift, the auction's easel just forward of her, its boxes on the steps of
    # the flight up, which they block until region 4: the secrets' refinement 19, 2026-12-06; §7l, 6. On foot she comes through Magnum's.)
    for name, deck, m in [("chips7", 7, 148.5), ("jet11", 11, 140.8), ("light6", 6, 241.5), ("popcorn6", 6, 228.7), ("popcorn7", 7, 200.0), ("lamp7", 7, 224.0), ("towels9", 9, 144.5),
                          ("guitar6", 6, 138.9), ("auction7", 7, 109.0), ("entourage7", 7, 73.4), ("lobby7", 7, 74.6), ("carpet7", 7, 85.2), ("arcade7", 7, 190.1)]:
        add(point(name, "place", exact_x(m), floor_y(deck)))
    # (Deck 6's fill, its play (2026-12-02): `fill6` at the midships trunk's door and its lamp (L3), walk aft through the
    # shop, the studio, the Windjammer, the gallery and the Library; `aisle6` in the theatre's foyer, walk aft down the
    # aisle (the usher, the cup, the two popcorns); `prom6` at the promenade's forward end by the binoculars, walk aft
    # (the deckhand, the reader, the power walkers).)
    # (`viking6`: deck 6's atrium walk, forward of the PHOTO SESSION sign, walk aft at the Photo Studio's Viking (81).)
    # (`cafe6`: the Internet Cafe's aft end by its crew door, walk forward at the technician rolling between his desk and
    # the printer's (83).) (`kid6`: aft of the sticker door's jet, walk forward at it (87).)
    # (`cork7`: deck 7, Magnum's aft of the piano (region 3 opens as she stands there, and the rope at its door with it): walk
    # forward at the barman's champagne, which he pops aft at her; on through to the atrium, and back aft, popped forward (88).)
    for name, deck, m in [("fill6", 6, 124.4), ("aisle6", 6, 207.5), ("viking6", 6, 93.8), ("couple6", 6, 87.5), ("cafe6", 6, 72.4),
                          ("kid6", 6, 46.5), ("cork7", 7, 119.6)]:
        add(point(name, "place", exact_x(m), floor_y(deck)))
    add(point("prom6", "place", exact_x(102.2), floor_y(6), [prop("route", "promenade")]))
    # (At 184.3 m since 2026-11-26: at 180.5 the walkway's gull, 181 m (plan-the-rest §7f, 6), dove on her as the page loaded;
    # 0.7 m aft of its reach, 1.7 m forward of the drill's boat.)
    # (The walkway's tarp, row 78 made over: 3.7 m forward of its flap's reach, she runs aft into it.)
    add(point("tarp7", "place", exact_x(132.5), floor_y(7), [prop("route", "promenade")]))
    add(point("carton7", "place", exact_x(184.5), floor_y(7)))   # (row 31: Tradewinds' aft end, the duty-free carton 4 m forward)
    add(point("hammock7", "place", exact_x(103.0), floor_y(7), [prop("route", "promenade")]))   # (row H: the hammock, 1 m aft of her seat in it)
    add(point("drill7", "place", exact_x(184.3), floor_y(7), [prop("route", "promenade")]))
    # The walkway past the drill, a step forward of its last column (219.23 m: the climb to deck 8 aft), book 11 aft of it.
    add(point("walkway_aft", "place", exact_x(218.5), floor_y(7), [prop("route", "promenade")]))
    # The promenade's aft end (part 11's P1): 3 m forward of the ladder let down from the walkway, the rope 6 m aft.
    add(point("promaft", "place", exact_x(205.7), floor_y(6), [prop("route", "promenade")]))
    # Deck 8 forward, 2.5 m forward of the party's balloons on the floor (part 11's item 14).
    add(point("party8", "place", exact_x(67.5), floor_y(8), [prop("route", "inside")]))
    # (Deck 8 forward's choir door at 35.3 m, src/world/choir.js: 2.5 m forward of it, the door on the screen ahead.)
    add(point("choir8", "place", exact_x(32.8), floor_y(8), [prop("route", "inside")]))
    # (Deck 8's two of 2026-12-10: the gallery, aft of the atrium staircase's foot, the gent filming 1.6 m aft on the screen
    # ahead; the corridor 2.4 m forward of the steward's stretch of rail, aft of the door that bursts open at 135.6 m.)
    add(point("gallery8", "place", exact_x(96.0), floor_y(8), [prop("route", "inside")]))
    add(point("polish8", "place", exact_x(138.0), floor_y(8), [prop("route", "inside")]))
    # (Deck 8 midships' door that bursts open at 135.6 m, 4.6 m forward of it: walking aft at it, it bursts as she comes and
    # never hits her from that side; aft of the room-service tray and the "Do Not Disturb" door.)
    add(point("swing8", "place", exact_x(131.0), floor_y(8), [prop("route", "inside")]))
    # (Row 62's flamingo dad, 153.2 to 157.3 m, his door 155.6 m: 2.8 m forward of his stretch, clear of the sprinkler at 148 m.)
    add(point("flamingo8", "place", exact_x(150.4), floor_y(8), [prop("route", "inside")]))
    # (The steward on his rounds, made again 2026-12-11: his doors 167.6, 171.6, 175.6 m, his first park at 166.4 m; 3.4 m
    # forward of him, clear of the flamingo dad's stretch, which ends at 157.3 m.)
    add(point("rounds8", "place", exact_x(163.0), floor_y(8), [prop("route", "inside")]))
    # (Deck 9's room-service round, row 51, 2026-12-11: her doors 123.6 and 127.6 m; 2.4 m forward of where it begins, aft
    # of the trunk's door she arrives by at 118 m.)
    add(point("service9", "place", exact_x(119.5), floor_y(9), [prop("route", "inside")]))
    # (`capekid9`: deck 9 aft, forward of the kid in a towel cape on his patrol, 233.5 to 241.5 m (row 63).)
    add(point("capekid9", "place", exact_x(230.5), floor_y(9), [prop("route", "inside")]))
    # (Row 73: deck 9's forward stairs' lobby, 3 m forward of the holiday granny's lap on the atrium's gallery.)
    add(point("scooter9", "place", exact_x(80.0), floor_y(9), [prop("route", "inside")]))
    # (`dome10`: deck 10's atrium gallery, before the pier between the two glass lifts, 2.7 m aft of the man photographing the dome's aft end
    # (his stretch 84.5 to 89.5 m): he is in the picture.)
    add(point("dome10", "place", exact_x(92.2), floor_y(10), [prop("route", "inside")]))
    # (`hide10`: deck 10's atrium gallery, just aft of the two glass lifts, 2.5 m forward of the column the girl at hide-and-seek
    # is behind (97.1 m; the other one 101.4 m).)
    add(point("hide10", "place", exact_x(94.6), floor_y(10), [prop("route", "inside")]))
    # (`sheet10`: deck 10 midships, 4.4 m forward of the bedmaker shaking out her sheet in her doorway at 163.6 m (10F),
    # just aft of the sprinkler's rain.)
    add(point("sheet10", "place", exact_x(159.2), floor_y(10), [prop("route", "inside")]))
    # (`guest10`: deck 10 midships, 3 m aft of the guest of 10230's stretch (173.5 to 180.5 m, row 65), 4.1 m forward of his
    # door at 187.6 m: his aft end in the picture, clear of the "Do Not Disturb" door at 171.6 m.)
    add(point("guest10", "place", exact_x(183.5), floor_y(10), [prop("route", "inside")]))
    # (`goggles10`: deck 10 aft, 1.4 m aft of the door that flies open at 223.6 m (past it), 2.6 m forward of the two brothers in
    # swim goggles running between their doors at 227.6 and 231.6 m (row 66): they are in the picture.)
    add(point("goggles10", "place", exact_x(225.0), floor_y(10), [prop("route", "inside")]))
    # (`sofa10`: deck 10's midship stairs' lobby, 2.2 m aft of the flight's foot: the stuck sofa and its two men in front of her.)
    # (`fan10`: deck 10's aft lobby, at the foot of the stairs the fan with his beer sits on; 10BH, 2026-12-14.)
    add(point("fan10", "place", exact_x(194.6), floor_y(10), [prop("route", "inside")]))
    add(point("sofa10", "place", exact_x(105.5), floor_y(10), [prop("route", "inside")]))
    # (`cafe11`: the Garden Café past its first two tables, the buffet ahead of her; `washie11`: by the mojito bar, 5 m forward of Washie.)
    add(point("cafe11", "place", exact_x(168.8), floor_y(11), [prop("route", "inside")]))
    add(point("washie11", "place", exact_x(156.8), floor_y(11), [prop("route", "inside")]))
    # (`carpenter11`: deck 11's midship lobby, just aft of the lift, 2 m aft of the stairs' foot: the carpenter on them in the picture.)
    add(point("carpenter11", "place", exact_x(109.0), floor_y(11), [prop("route", "inside")]))
    # (`bar11`: deck 11's aft lobby, the stairs' fan and the queue for the Sports Bar ahead of her; with `&regions=1,2,3,4,5,6,7,8` the bar is open.)
    add(point("bar11", "place", exact_x(196.4), floor_y(11), [prop("route", "inside")]))
    # (`reader11`: the Great Outdoors, past the crates: the reader at the first parasol's table 3 m aft.)
    add(point("reader11", "place", exact_x(233.4), floor_y(11), [prop("route", "inside")]))
    # (`salon11`: the aerobics studio, the salon's doorway 2.6 m forward: the man under the hood dryer just past it.)
    add(point("salon11", "place", exact_x(67.6), floor_y(11), [prop("route", "inside")]))
    # (`aerobics11`: the same studio, aft of its lamp: the man with the elastic band, the lamp lit on the way to him.)
    add(point("aerobics11", "place", exact_x(73.2), floor_y(11), [prop("route", "inside")]))
    # (`barbell11`: the gym, the man with the barbell 1.5 m aft, clear of the blue ball's roll; its lamp, 16 m forward, counted as passed.)
    add(point("barbell11", "place", 5226, floor_y(11), [prop("route", "inside"), prop("passed", "cp_gym")]))
    # (`hatpair11`: past the reader, the couple and the sun hat at the last table 2.4 m aft.)
    add(point("hatpair11", "place", exact_x(238.6), floor_y(11), [prop("route", "inside")]))
    # (`towels10`: deck 10's aft end, between the standing cart at 237.7 m and the last cabin's door: the linen cart at 241.05 m,
    # 2.3 m aft, where she folds towel animals.)
    add(point("towels10", "place", exact_x(238.75), floor_y(10), [prop("route", "inside")]))
    # (Item 6: deck 9's midship stairs' lobby, just aft of the stairs' spot, the golfer 3.6 m forward at 103.4 m, his cup at 105.8 m.)
    add(point("golfer9", "place", exact_x(107.0), floor_y(9), [prop("route", "inside")]))
    # (Deck 9's officers' corridor, just forward of the officer measuring it: part 11's deck 9, item 7. At 53.2 m since
    # 2026-12-13: at 52.0, in the cadets' planes' lane (item 8, their planes lie up to about 51.6 m), a plane sat her down.)
    add(point("officer9", "place", exact_x(53.2), floor_y(9), [prop("route", "inside")]))
    # (Deck 9's item 8: `cadets9` between the cadets' doors, the planes crossing her; `waltz9` at the couple's forward end,
    # by the captain's door, walk aft at them: aft of them is the planes' lane.)
    add(point("cadets9", "place", exact_x(48.0), floor_y(9), [prop("route", "inside")]))
    # (The honeymooners at their door, 2.5 m aft of it, their picture made again: the user, 2026-12-13.)
    add(point("honeymoon9", "place", exact_x(132.5), floor_y(9), [prop("route", "inside")]))
    add(point("waltz9", "place", exact_x(29.8), floor_y(9), [prop("route", "inside")]))
    # (Deck 11's towel war, by the chess set, the two ladies 4 m aft of her.)
    add(point("towelwar11", "place", exact_x(112.0), floor_y(11), [prop("route", "inside")]))
    # (Deck 8's two ends, for playing the deck through: inside, by the forward terrace's wall at 21.4 m and by the aft
    # hallway, 7 m forward of the aft terrace (at 249.5 m she stood behind the stern plating).)
    add(point("fwd8", "place", exact_x(23.0), floor_y(8), [prop("route", "inside")]))
    add(point("aft8", "place", exact_x(244.0), floor_y(8), [prop("route", "inside")]))
    # Deck 7, the Art Gallery's doorway: the painting carried to and fro aft of it (part 11's item 10).
    add(point("gallery7", "place", exact_x(131.0), floor_y(7), [prop("route", "inside")]))
    # (§4 2.1, 2026-11-19: a start by each thing to find that had none near it, for the user to judge
    # where they lie: the dry store's door (deck 4), the maid's cabin's door (deck 6), the knitting lady's
    # (deck 5, aft of her basket), Shore excursions' desk (deck 5), the Stardust balcony's far end (deck 7).)
    for name, deck, m in [("store4", 4, 161.5), ("maid6", 6, 46.5), ("knit5", 5, 28.0), ("hall5", 5, 110.6), ("shore5", 5, 133.4), ("cucina", 5, 152.6), ("seasons", 5, 169.3), ("seas5", 5, 206.6),
                          ("balcony7", 7, 236.0),
                          # (`search5`: deck 5's forward lift, the security officer on the stairs 1.9 m forward.)
                          ("search5", 5, 80.9),
                          # (`rehearsal5`: 2 m aft of deck 5's aft stairs, the show's dancers rehearsing on them, 2026-12-18.)
                          ("rehearsal5", 5, 201.0),
                          # (`vases7`: 1.9 m aft of deck 7's forward stairs, the florist's vases on their steps, 2026-12-18.)
                          ("vases7", 7, 80.9),
                          # (`scenery7`: 1.9 m aft of deck 7's aft stairs, the theatre's paintings on their steps, 2026-12-18.)
                          ("scenery7", 7, 200.9),
                          # (`wedding11`: 1.9 m aft of deck 11's forward stairs, dressed for the wedding, 2026-12-18.)
                          ("wedding11", 11, 80.9),
                          # (Deck 4's fill, part 11's third round, step 3b: a start just short of each new thing, walking
                          # aft unless said: the tourist (walk forward from aft of the luggage), the minibar stewardess, the
                          # rail (walk forward: it stands inside the first vacuum's round, which ends at 143.2 m), the pillow fight, the towel
                          # steward, the electrician, the housekeeper and the skateboard.)
                          ("tourist4", 4, 31.8), ("minibar4", 4, 82.4), ("rail4", 4, 144.6), ("pillows4", 4, 147.2),
                          ("towels4", 4, 168.6), ("board4", 4, 184.6), ("hurry4", 4, 203.8)]:
        add(point(name, "place", exact_x(m), floor_y(deck)))
    # (Near-catch 1, Bumbot at the Seven Seas' pass, deck 5 aft: walled off from La Cucina's side; 2026-11-24.)
    add(point("pass5", "place", x_of(238), floor_y(5)))
    # The Library, 6 m short of its return trolley: near-catch 2 (walk aft; remade 2026-11-24, docs/near-catch-2-remake-log.md).
    add(point("quiet", "place", exact_x(185), floor_y(6)))
    # (Near-catch 3, the stage: by the stage door, 1.5 m short of the stage's forward curtain, where she is taken.)
    add(point("stage", "place", exact_x(242.5), floor_y(6)))
    add(point("manager6", "place", exact_x(248.5 - 34 / 48), floor_y(6)))     # (by the stage manager, past the lamp and the trap door)
    # Region 8's: the aft terrace she climbs to, the sun deck by the old lady, the technical ladder's
    # foot, the funnel's top.
    for name, m in (("terrace", 217), ("technical", 164.6), ("teppanyaki", 183)):
        add(point(name, "place", exact_x(m), floor_y(12)))
    # (Between the sunbather and the birdwatcher; a hit of his sends her to the technical ladder's lamp, not to deck 3, 2026-12-17.)
    add(point("sundeck", "place", exact_x(138.2), floor_y(12), [prop("passed", "cp_technical")]))
    # (The tai chi class, 3.8 m short of it coming from aft: 55, 2026-12-17.)
    add(point("taichi12", "place", exact_x(125.3), floor_y(12), [prop("passed", "cp_technical")]))
    # (Champs' fan, 3.2 m short of her coming from aft: 56, 2026-12-18.)
    add(point("fan12", "place", exact_x(98.0), floor_y(12), [prop("passed", "cp_technical")]))
    # (`wedding12`: in Champs, 4 m short of where the wedding planner sees her, Cagney's lamp counted as passed, as on her way down from the funnel: the whole cake sequence, the user, 2026-12-17.)
    add(point("wedding12", "place", exact_x(92.5), floor_y(12), [prop("passed", "cp_technical")]))
    # Region 9's: by the wedding cake in Cagney's, in Splash Academy, at the captain's door.
    # (Cagney's lamp, by the ladder she comes down, counted as passed.)
    add(point("shuffle12", "place", exact_x(162.3), floor_y(12), [prop("passed", "cp_technical")]))      # (the shuffleboard, just aft of it: 54, 2026-12-17)
    add(point("cagneys", "place", exact_x(168.9), floor_y(12), [prop("passed", "cp_technical")]))
    # (Just past Splash Academy's doorway from Entourage: 43 m was in the tag kids' lane, 2026-11-27.)
    add(point("kids", "place", exact_x(45.8), floor_y(7)))
    # (Deck 7's forward end, Splash Academy's forward wall: to walk the whole deck aft, the user's play-test, 2026-12-07.)
    add(point("deck7", "place", exact_x(22.6), floor_y(7)))
    add(point("captain", "place", exact_x(30.4), floor_y(9)))
    # Region 10's: the balcony forward of the spa (the hatch's top), deck 8 a few doors from
    # cabin 8206 ("home"; "cabin" is inside it). (The mooring deck is "bow".)
    add(point("sunset", "place", exact_x(28.0), floor_y(11)))
    add(point("home", "place", exact_x(52.0), floor_y(8)))
    from build_world import funnel_top as _top
    add(point("funnel", "place", _top()["x0"] + 20, _top()["y"]))
    # (By the foot of the funnel's stairway, on the roof: its gulls and gusts, gag 21.)
    add(point("stairway", "place", _top()["foot"][0] - 24, _top()["foot"][1]))
    # Deck 7's stern strip is outdoors with no way in: the deck is not cut away while she is on it.
    # Nor are the aft terraces behind the end walls (decks 8-10): she is hidden behind the ship's side.
    x0, x1 = STERN_STRIP_7
    add(area("stern-strip-7", "outdoors", x0, floor_y(7), x1 - x0, 0, [prop("deck", 7, "int")]))
    # Deck 11's open front, the same (the user): the ship's side closed, the plating sloping up to deck
    # 12 over it, and its floor's edge, there whether she is out on it or not.
    fa, fb = front_bulwark_11()
    add(area("front-11", "outdoors", fa, floor_y(11), fb - fa, 0, [prop("deck", 11, "int"), prop("end", "fwd")]))
    # The mooring deck at the bow, the same (the user, 2026-11-18: landing on it from the glide, its floor's
    # edge and the plating under it changed as the deck was cut open; "closed always"): from the stem to deck
    # 7's front wall, the side closed under its railing, the plate sloping over its forward end in front of her.
    wa7 = next(wa for deck, wa, wb in end_walls() if deck == 7)
    add(area("bow-7", "outdoors", col(BOW["stem"][7]) * TILE, floor_y(7), wa7 * TILE - col(BOW["stem"][7]) * TILE, 0,
             [prop("deck", 7, "int"), prop("end", "fwd")]))
    for deck, wa, wb in end_walls():
        if deck != 7 and metres(wb) > (EXTENT[deck][0] + EXTENT[deck][1]) / 2:
            x1 = col(EXTENT[deck][1]) * TILE
            add(area(f"stern-terrace-{deck}", "outdoors", wb * TILE, floor_y(deck), x1 - wb * TILE, 0,
                     [prop("deck", deck, "int")]))

    # Stairs: in each core, flights zigzag from deck 4 up to deck 12. Each is a two-point polyline
    # from its lower end to its upper end; holding the key carries her on through a landing.
    for core, (a, b) in CORES.items():
        left, right = col(a) * TILE + 4 * TILE, col(a) * TILE + 15 * TILE
        for deck in PLAYABLE[:-1]:
            x0, x1 = (left, right) if deck % 2 == 0 else (right, left)
            y0, y1 = floor_y(deck), floor_y(deck + 1)
            add({"id": 0, "name": f"stairs-{core}-{deck}-{deck + 1}", "type": "stairs", "x": x0, "y": y0,
                 "width": 0, "height": 0, "rotation": 0, "visible": True,
                 "polyline": [{"x": 0, "y": 0}, {"x": x1 - x0, "y": y1 - y0}],
                 "properties": [prop("lock", lock_text(FLIGHT_LOCKS.get((core, deck + 1))))]})
        for deck in PLAYABLE:
            add(point(f"sign-deck-{deck}-{core}", "sign", col(b) * TILE - 3 * TILE, floor_y(deck) - 80,
                      [prop("text", f"DECK {deck}"), prop("style", "plaque")]))

    # Side walks (§5.3), level with their deck's floor so she simply runs along them (the user,
    # 2026-11-02): each deck from 6 to 10 across the atrium, and deck 12 over deck 11's pool area,
    # a floor like any other (↓ dropped her through it into a pool until 2026-12-17, the user: it served no purpose). The atrium's dressing (pillars, skylight) is its own.
    lo, hi = ATRIUM["decks"]
    ax0, ax1 = col(ATRIUM["span"][0]) * TILE, col(ATRIUM["span"][1]) * TILE
    for d in range(lo + 1, hi + 1):
        add(area(f"sidewalk-atrium-{d}", "sidewalk", ax0, walk_y(d), ax1 - ax0, 0, [prop("style", "atrium")]))
    pa, pb = (col(m) * TILE for m in POOL_OPENING)
    add(area("sidewalk-pool", "sidewalk", pa, floor_y(12), pb - pa, 0, [
        prop("style", "deck")]))
    add(area("atrium", "atrium", ax0, floor_y(hi + 1) + TILE, ax1 - ax0, floor_y(lo) - floor_y(hi + 1) - TILE, [
        prop("levels", ",".join(str(walk_y(d)) for d in range(lo + 1, hi + 1)))]))
    for deck, a, b in ALL_POOLS:
        add(area(f"pool-{a}", "pool", col(a) * TILE, floor_y(deck) + 4, (col(b) - col(a)) * TILE, POOL_DEPTH - 4,
                 [prop("deck", deck, "int")]))
    walks = [{"deck": str(d), "y": walk_y(d)} for d in range(lo + 1, hi + 1)]
    # The atrium's double staircase, decks 5 to 6 (the ship's own, the user's stairs overhaul, 2026-12-11): one foot in
    # the atrium's middle, in front of the two glass lifts, and an arm round each side of them up to deck 6. One object:
    # its line runs from the foot to the aft arm's top, the forward arm the mirror (`horseshoe`; its geometry is
    # `HORSESHOE` in src/config.js, its pictures tools/build_atrium.py's).
    lift_x = x_of(sum(ATRIUM["span"]) / 2)
    a, b = ATRIUM["stairs"]
    add({"id": 0, "name": f"stairs-atrium-{a}-{b}", "type": "stairs", "x": lift_x, "y": floor_y(a),
         "width": 0, "height": 0, "rotation": 0, "visible": True,
         "polyline": [{"x": 0, "y": 0}, {"x": HORSESHOE_TOP, "y": walk_y(b) - floor_y(a)}],
         "properties": [prop("lock", lock_text(FLIGHT_LOCKS.get(("atrium", b)))), prop("horseshoe", True, "bool"),
                        # (How high the lifts' pier behind it rises: to the atrium's top.)
                        prop("pierTop", floor_y(hi + 1) + TILE, "int")]})

    # Elevators (§5.1): one in each core, aft of the stairs, decks 4-12, and the atrium's glass one,
    # decks 5-10, opening onto the side walks. Floors are listed top to bottom with each deck's
    # number and the region its landing is in: a landing lights once its region is open (and its flag
    # is set, LANDING_FLAGS), so an elevator never opens onto a place she can't reach yet (§6.1.2).
    def lift(name, x, decks, glass=False):
        decks = sorted(decks, reverse=True)
        stand = walk_y if glass else floor_y
        m = metres(x // TILE)
        props = [prop("floors", ",".join(str(stand(d)) for d in decks)),
                 prop("decks", ",".join(str(d) for d in decks)),
                 prop("regions", ",".join(str(region_at(d, m)) for d in decks)),
                 prop("flags", ",".join(LANDING_FLAGS.get((name, d), "") for d in decks))]
        if glass:
            props.append(prop("glass", True, "bool"))
        add(point(f"lift-{name}", "lift", x, floor_y(decks[0]), props))

    for core, (a, b) in CORES.items():
        lift(core, col(a) * TILE + 18 * TILE, PLAYABLE)
    # (Two glass lifts side by side, both working, decks 6 to 10: the user, 2026-12-11.)
    for name, side in (("atrium", -1), ("atrium-aft", 1)):
        lift(name, lift_x + side * round(ATRIUM["lifts"] * 48), range(ATRIUM["lift"][0], ATRIUM["lift"][1] + 1), glass=True)

    # Venue signs; cabin doors along the corridors (background, muted), numbered from the bow. The
    # corridor's back wall is the starboard side's cabins (the game looks from port), numbered as on
    # the real ship: deck, then 2xx, one by one, so cabin 8206 lands where it is on deck 8.
    cabins_before = {}
    for deck, a, b, name, kind in VENUES:
        if kind == "cabins":
            # Only under a ceiling: where the deck above ends, the corridor is an open terrace.
            cols = [c for c in range(col(a), col(b))
                    if covered(deck, metres(c)) and not in_structure(deck, c) and not in_end_wall(deck, c)]
            runs = []
            for c in cols:
                if runs and runs[-1][1] == c:
                    runs[-1][1] = c + 1
                else:
                    runs.append([c, c + 1])
            for c0, c1 in runs:
                xs = list(range(c0 * TILE + 60, c1 * TILE - 30, 192))
                first = deck * 1000 + 202 + cabins_before.get(deck, 0)
                cabins_before[deck] = cabins_before.get(deck, 0) + len(xs)
                if deck == OUR_CABIN["deck"] and c0 * TILE < x_of(OUR_CABIN["m"]) < c1 * TILE:
                    i = min(range(len(xs)), key=lambda i: abs(xs[i] + 17 - x_of(OUR_CABIN["m"])))
                    assert first + i == OUR_CABIN["number"], (first + i, OUR_CABIN)
                    add(point(f"cabin-{OUR_CABIN['number']}", "cabin", xs[i] + 17, floor_y(deck),
                              [prop("number", OUR_CABIN["number"], "int")]))
                    # ?at=cabin: inside, where she comes in through its door.
                    add(point("cabin", "place", xs[i] + 17, floor_y(deck), [prop("route", "cabin")]))
                # The linen room's crew door, held open, in a cabin door's place (LINEN_ROOM).
                if deck == LINEN_ROOM["deck"] and c0 * TILE < x_of(LINEN_ROOM["m"]) < c1 * TILE:
                    i = min(range(len(xs)), key=lambda i: abs(xs[i] + 17 - x_of(LINEN_ROOM["m"])))
                    add(point("linen-room", "linen", xs[i] + 17, floor_y(deck), [prop("lock", lock_text(LINEN_ROOM.get("lock")))]))
                    add(point("linen", "place", xs[i] + 17, floor_y(deck), [prop("route", "linen")]))
                add(area(f"cabins-{deck}-{c0}", "decor", c0 * TILE, floor_y(deck), (c1 - c0) * TILE, 0, [
                    prop("kind", "cabindoors"), prop("first", first, "int"), prop("last", first + len(xs) - 1, "int"),
                    prop("coreBefore", in_core(metres(c0 - 1)), "bool"), prop("coreAfter", in_core(metres(c1)), "bool")]))
        elif indoor(deck, (a + b) / 2) and kind != "start" and deck not in FURNISHED:  # a wall to hang on
            add(point(f"sign-{deck}-{a}", "sign", (x_of(a) + x_of(b)) / 2, floor_y(deck) - 100,
                      [prop("text", name.split(" (")[0].upper())]))

    # Progression (§6.1, docs/population.md): the regions' boxes, the blocks' signs and what lifts
    # them, the cards' colours; the cards where their givers will stand, and the triggers standing in
    # for scenes (step 0 of docs/build-plan.md).
    for n, boxes in REGIONS.items():
        for deck, a, b, route in boxes:
            lo, hi = max(a, EXTENT[deck][0] - 3), min(b, LENGTH)
            add(area(f"region-{n}-{deck}-{a:g}-{route}", "region", x_of(lo), floor_y(deck), x_of(hi) - x_of(lo), 0, [
                prop("region", n, "int"), prop("deck", deck, "int"), prop("route", route)]))
    add(point("progression", "progression", 0, 0, [
        prop("cards", json.dumps(CARDS)),
        prop("blocks", json.dumps({k: {"what": w, "sign": s, "lift": lock_text(lift), **({"only": rest[0]} if rest else {})}
                                   for k, (w, s, lift, *rest) in BLOCKS.items()}))]))
    for card, (deck, m, needs) in CARD_SPOTS.items():
        # (The Officer's card lies on the deck where it was dropped; a card with no giver yet, on a table.)
        add(point(f"card-{card}", "card", exact_x(m), floor_y(deck), [prop("card", card), prop("needs", needs or ""),
                                                                     prop("floor", card == "off", "bool")]))
    for flag, deck, m, needs in TRIGGERS:
        add(area(f"trigger-{flag}", "trigger", x_of(m - 1), floor_y(deck) - DECK_PITCH + TILE, x_of(m + 1) - x_of(m - 1),
                 DECK_PITCH - TILE, [prop("flag", flag), prop("needs", needs or "")]))

    # Checkpoints (crew cabin doors, §5.5): none for now (the user, 2026-11-03): they come back
    # when the ship is split into unlockable areas. Until then she always starts again at the
    # gangway.

    # Bumbot's spots (§4): none for now (the user, 2026-11-07): they are mapped in again later, with
    # his near-catches' tests. The game still places a `bumbot` point (activity, escape).

    # Tangerines (§6.3): none for now (the user, 2026-11-09), until it is decided whether the dash
    # stays. The game still places a `tangerine` point, on a side table.

    # Escape trunks (§5.1): a door on each deck listed, top to bottom, all at the same x. Each door
    # sits on an indoor wall, clear of the stair cores and the atrium.
    for name, m, decks, opts in TRUNKS:
        for deck in decks:
            assert (deck in PLAYABLE or on_crew_deck(deck, m)) and indoor(deck, m) and not in_core(m) and not in_atrium(deck, m) \
                and clear_of_ladders(deck, m), \
                f"trunk {name}: no wall for a door on deck {deck} at {m} m"
        props = [prop("floors", ",".join(str(floor_y(d)) for d in sorted(decks, reverse=True)))]
        if opts.get("one_way"):
            props.append(prop("oneWay", True, "bool"))
        if opts.get("card"):
            props.append(prop("card", opts["card"]))
        add(point(f"trunk-{name}", "trunk", x_of(m), floor_y(max(decks)), props))

    # Furnishing, a first test from the art style test (docs/progress-decisions.md, before the build log): muted, so it never reads as
    # interactive. Each piece stands on the floor, on another piece, or hangs on the wall `dy`
    # pixels up. Sizes come from the art atlas (tools/build_ship_art.py).
    art = json.loads((ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf-8"))["frames"]
    height = lambda frame: art[frame]["frame"]["h"]
    width = lambda frame: art[frame]["frame"]["w"]

    def put(deck, m, frame, dy=0, flip=False, x=None, front=False):
        # At the exact spot, not snapped to a tile's middle: pieces set round each other stay even.
        # `front`: drawn in front of her (a railing on the deck's near side).
        # (A background piece's twin for its place: the user's wash levels, tools/wash_levels.py.)
        props = [prop("frame", wash_frame(frame, deck, metres((x if x is not None else exact_x(m)) // TILE))), prop("dy", dy, "int")]
        if flip:
            props.append(prop("flip", True, "bool"))
        if front:
            props.append(prop("front", True, "bool"))
        add(point(f"prop-{len(objs)}", "prop", x if x is not None else exact_x(m), floor_y(deck), props))

    def around(deck, m, middle, chair, on_top=None, gap=None, faces_left=False, sides=(True, True), chair_dy=0, dy=0):
        """A table (or anything) with a chair at each side, facing it, the same distance away (the
        user, 2026-11-03): by default each chair's seat tucked a little under the table's edge.
        `faces_left`: the chair was drawn facing left; `sides`: which of the two chairs to put; `chair_dy`: the chairs
        that much lower (negative), the floor's tiles drawn over what goes under it; `dy`: the table and its chairs together."""
        cx = exact_x(m)
        off = gap if gap is not None else (width(middle) + width(chair)) // 2 - 5
        if sides[0]:
            put(deck, 0, chair, chair_dy + dy, flip=faces_left, x=cx - off)
        if sides[1]:
            put(deck, 0, chair, chair_dy + dy, flip=not faces_left, x=cx + off)
        put(deck, 0, middle, dy, x=cx)
        if on_top:
            put(deck, 0, on_top, height(middle) + dy, x=cx)

    # The bow (§5.3): the sun painted on its hull, and the mooring deck's bollards and cleats.
    lx0, ly0, lx1, ly1 = livery_box()
    stem = [(round(stem_x(r / 4)), r * TILE // 4) for r in range(4 * (FLOOR_ROW[7] + 1), 4 * (WATER_ROW + 3) + 1)]
    add(area("livery", "livery", lx0, ly0, lx1 - lx0, ly1 - ly0, [
        prop("stem", ",".join(f"{x}:{y}" for x, y in stem))]))
    add(promenade())
    # Inside, each promenade door on the rooms' wall, where E uses it (no sign: the door says it,
    # the user, 2026-11-03).
    for m in PROMENADE["doors"]:
        put(PROMENADE["deck"], m, "door-deck", x=x_of(m))
    # The mooring deck: bollards and a cleat, the side railing in front of them and of her (the
    # user, 2026-11-07), from the tip all the way back to deck 7's front wall (its last piece runs
    # on under the wall).
    put(7, 6, "bollard-bg")
    put(7, 10.5, "cleat-bg")
    put(7, 15, "bollard-bg")
    rail_w = width("railing-bg")
    for x in range(col(BOW["stem"][7]) * TILE + 30, end_walls()[0][1] * TILE + rail_w // 2, rail_w):
        put(7, 0, "railing-bg", x=x, front=True)
    # The bridge's windows on deck 10, looking out to sea.
    # Big panes in two runs, the sky and the sea in them, a stretch of wall between them and after
    # them for the clock and the screens (the user, 2026-11-06).
    for a, b in ((28.7, 33.0), (34.4, 37.6)):
        add(area(f"bridge-windows-{a}", "decor", exact_x(a), floor_y(10) - 104, exact_x(b) - exact_x(a), 56,
                 [prop("kind", "bridgewindows")]))

    # The gangway lobby, deck 4, made again after the user's photo (the user, 2026-12-19: 4A): its back one picture, the panels, the ceiling and the side door with the live sky in its
    # portholes (`roompicture`, tools/build_gangway.py). At sea: the door shut, the bag scanner off. The way out's sign points at the door; the officer's desk and the ship's picture
    # beside him, clear of his head (he stands at 65.6 m); the fire point; the scanner, its trays; the banner by the checkpoint's door (72 m); the plant by the stairs. Its ends
    # are walls with doors, as between all the ship's parts.
    for name, px, dy in (("exit-sign", 66, 92), ("picture-ship", 226, 62), ("gw-desk", 231.5, 0), ("extinguisher", 342, 14), ("gw-scanner", 424, 0), ("gw-trays", 500, 0),
                         ("gw-banner", 534, 0), ("plant", 628, 0)):
        put(4, 0, f"{name}-bg", dy, x=exact_x(60) + px)
    put(4, 66.6, "hose-cabinet-bg", 18)
    # Deck 3's crew corridor (the user, 2026-11-14), plainer than the guests' decks: painted panels
    # over a green dado, pipes and a cable tray under the deck above, tube lights, a steel handrail
    # (the game draws these: `crewdeck`); the Medical Center's plaque (NCL's plan; its door is the plan's room's,
    # `medical` in tools/population.py), a seat to wait on by it; the fire point; the crew's notice board, a clock and the water cooler by her cabin's door;
    # the way out shown toward the ladder's door. Her cabin's door and its sign are the plan's room's
    # (tools/population.py, `crewcabin`), the ladder's door the trunk's.
    a, b = CREW_DECK["span"]
    add(area("crew-deck", "decor", col(a) * TILE + TILE, floor_y(crew), (col(b) - col(a) - 2) * TILE, 0,
             [prop("kind", "crewdeck")]))
    put(crew, 83.3, "hose-cabinet-bg", 20)
    put(crew, 84.1, "extinguisher-bg", 14)
    add(point("sign-medical", "sign", exact_x(CREW_DECK["medical"]), floor_y(crew) - 84,
              [prop("text", "Medical Center"), prop("style", "plaque")]))
    put(crew, 86.45, "first-aid-bg", 46)
    put(crew, 87.35, "gallery-bench-bg")
    put(crew, 87.98, "notice-board-bg", 44)   # (left of where she stops at the intro's end: src/intro.js, WALK)
    put(crew, 91.3, "wall-clock-bg", 50)
    put(crew, 92.3, "water-dispenser-bg")
    put(crew, 93.2, "exit-sign-bg", 90)      # (between two tube lights, not on one)
    add(point("sign-deck-3", "sign", exact_x(97.0), floor_y(crew) - 80, [prop("text", "DECK 3"), prop("style", "plaque")]))

    # Deck 5, furnished from the user's photos (§5.3): the atrium café and Guest Services, the shore
    # excursions and reservations desks, La Cucina, the Four Seasons and the Seven Seas.
    def decor(name, kind, x0, x1, deck=5, **props):
        extra = []
        doors = [(d, m) for d, m, _ in part_doors()] + [(d, m) for d, ps in DOOR_PASSAGES.items() for m in ps]
        if kind == "doorway" and any(d == deck and abs(exact_x(m) - x0) <= 8 for d, m in doors):
            extra = [prop("post", False, "bool")]      # the wall with its door is the post
        add(area(name, "decor", x0, floor_y(deck), x1 - x0, 0,
                 [prop("kind", kind)] + [prop(k, v) for k, v in props.items()] + extra))

    def dinner(m, table, chair, lamp=None):
        around(5, m, table, chair, lamp)

    # The atrium's floor: the café on the forward side, Guest Services aft (the user's photos).
    for m in (83.6, 85.6):
        around(5, m, "cafe-table-bg", "cafe-chair-bg")
    put(5, 86.4, "pastry-case-bg")
    put(5, 98.3, "palm-bg")
    # (Guest Services as in the user's photos, 2026-12-12: its fluted wall and its long counter are the atrium's own
    # pictures, tools/build_atrium.py; the small counter and the desk with a screen are gone; its sign a lit box under
    # the ceiling, over the counter's middle.)
    add(point("sign-guest-services", "sign", exact_x(ATRIUM["span"][0]) + 856, floor_y(5) - 109,
              [prop("text", "GUEST SERVICES"), prop("style", "lit")]))
    # The Excursion Hall, redecorated from the user's photo and a gallery of the real desks (2026-12-15): its whole back is one
    # picture over the live sea, the atrium's cream wall and columns going on, Shore Excursions' counter with its two lit maps,
    # Restaurant Reservations' padded counter before burl wood, windows either side of it (tools/build_excursion.py,
    # src/world/roompicture.js). Here what stands and hangs in front of it: the brochure stands, the travel posters in the
    # picture's gilded frames. (The flags stand on the padded counter, 34 px up: `DESK_FLAGS`, `keep_flag`.)
    put(5, 112.6, "brochure-stand-bg")
    put(5, 114.0, "poster-beach-bg", 46, x=x_of(114.0) - 30)
    put(5, 116.4, "poster-fjord-bg", 46)
    put(5, 118.4, "poster-city-bg", 46)
    put(5, 121.0, "orchid-bg")
    put(5, 122.0, "poster-sail-bg", 46)      # (the fourth browser's: the user, 2026-11-29)
    put(5, 134.0, "brochure-stand-bg")
    add(point("sign-shore-excursions", "sign", exact_x(110) + 992, floor_y(5) - 109,
              [prop("text", "SHORE EXCURSIONS"), prop("style", "lit")]))
    put(5, 143.6, "easel-sign-bg")
    put(5, 146.5, "palm-bg")
    # La Cucina: the marble portico on its grey-blue wall, then dark wood, dark tables with lamps,
    # windows with beige drapes (the user's photos).
    decor("cucina-portico", "portico", x_of(151.8), x_of(151.8), text="La Cucina")
    put(5, 150.5, "menu-lectern-bg")
    cucina = [155.5, 159.8, 164.1]
    decor("cucina-windows", "dinewindows", x_of(150), x_of(168), xs=",".join(str(x_of(m)) for m in cucina))
    for m in cucina:
        dinner(m, "cucina-table-bg", "cucina-chair-bg")      # (bigger, 2026-11-26: tools/build_ship_art.py)
    put(5, 153.7, "wine-barrel-bg")     # (by the portico: La Cucina's waiter flames pasta at his trolley where it stood, part 11's 21; the user, 2026-11-29)
    put(5, 161.95, "olive-tree-bg")
    put(5, 166.7, "wine-trolley-bg")      # (clear of the pantry's crew door at 166 m)
    # The Four Seasons, redecorated from the user's photos (2026-12-15): its whole back is one picture over the live sea, cherry
    # wood with a window and a chandelier at every table (tools/build_seasons.py, src/world/roompicture.js). Here what stands in
    # front of it: the white-cloth tables with grey velvet armchairs, the sideboard, the swan, the trolley, the service station.
    for i, m in enumerate((171.0, 175.4, 179.8, 184.2, 188.6)):
        around(5, m, ("seas-table-dinner-bg", "seas-table-flowers-bg")[i % 2], "velvet-chair", gap=(21, 19)[i % 2])
    # (The two cabinets at its ends at 12%, the rest of what stands here at the deck's 20%: the user, 2026-12-15, "too washed out".)
    put(5, 168.9, "sideboard-lt")
    put(5, 177.6, "ice-swan-bg")
    put(5, 186.4, "dessert-trolley-plate-bg")      # (a plate for its right dome, its tangerine on it: population `SEATS`)
    put(5, 192.6, "service-station-lt")
    # The Seven Seas, redecorated from the user's photo (2026-12-15): its whole back is one picture over the live sea, taupe
    # panels, white columns, a window at every table and the lit glass of the waves in the middle (tools/build_sevenseas.py,
    # src/world/roompicture.js). Here what stands in front of it.
    # Its entrance, straight off the aft lobby (the user, 2026-11-03: make it clear): a welcome
    # station, the host's counter and the menu lectern, a brass plaque with the name over them.
    put(5, 203.3, "counter-bg")
    put(5, 204.3, "menu-lectern-bg")
    add(point("sign-seven-seas", "sign", exact_x(203.6), floor_y(5) - 62,
              [prop("text", "Seven Seas"), prop("style", "plaque")]))
    # (Under the last window stood the pass, not a table: near-catch 1 remade, 2026-11-24, the user. Its counter is
    # the game's own piece, `PASS` in src/config.js, tools/build_pass.py.)
    # (All of it at 12%, as the room's picture and its two diners: tools/wash_levels.py, the user, 2026-12-15.)
    for i, m in enumerate((208.6, 213.0, 217.4, 221.8, 238.2, 242.6)):
        dinner(m, ("seas-table-flowers-bg", "seas-table-dinner-bg")[i % 2], "dining-chair-side-bg")
    put(5, 225.2, "palm-bg")
    put(5, 234.8, "palm-bg")
    # Warm downlights along the public rooms' ceilings.
    for a, b in ((150, 168),):
        decor(f"downlights-5-{a}", "downlights", x_of(a), x_of(b))

    # Deck 6, after NCL's plan and the user's photos (§5.3). Clear of its trunk doors (118, 125, 240),
    # and the promenade doors (111, 138, 162, 186).
    # The Internet Café, at the end of the cabin corridor by the forward lobby.
    # (Its back is one picture since 2026-12-18, the user's 6C: the burl wood, the windows, the ceiling and the name on its banner, `roompicture`,
    # tools/build_cafe6.py. What stands here stands before it.)
    # (Four stations, a chair with its desk 26 px aft of it, 84 px apart and centred between the café's forward wall and
    # L10's crew door, 51 px free at each end; the last is the printer's desk, where the technician's chair stops (83):
    # the user, 2026-12-03, on 83's roughs, "the printer desk spaced evenly with the other desks", "all the desks have to
    # be moved left somewhat. To make more space near the checkpoint", "move all of the desks closer together a little
    # bit. Centered" (`docs/part-11-round-3/deck6/r83_layout.py`). The chairs stood at 65.6, 67.6, 69.6 m; the fern by
    # the printer is gone. The middle chair's x is the girl's in `tools/population.py`.)
    # (The forward station's chair is the technician's own, in his pictures; it rolls with him: `TECHS`.)
    for k in range(3):
        cx = exact_x(73) - 366 + 84 * k
        if k:
            put(6, 0, "office-chair-side-bg", x=cx)
        put(6, 0, "cafe-desk-bg", x=cx + 26)
    # (A footrest under the middle desk, under the feet of the girl at it: the desk drawn again over both, her `cover`.)
    put(6, 0, "footrest-bg", x=exact_x(73) - 282 + 19)
    # (The printer smaller, on a desk of its own, the user, 2026-12-03; it was on the floor at 71.6 m.)
    put(6, 0, "cafe-desk-bare-bg", x=exact_x(73) - 114 + 26)
    put(6, 0, "printer-small-bg", height("cafe-desk-bare-bg"), x=exact_x(73) - 114 + 26)
    # The Bliss Ultra Lounge: its room is one picture with the sofa, the tub chairs, the stage and the bar in it
    # (tools/build_bliss.py, src/world/bliss.js; the user's redecoration from their photos, 2026-12-15), a dotted carpet
    # (the one carpet: the user, 2026-11-03). Here what stands in it: the two speaker stands and the DJ's booth.
    # (The stand 26 px forward, and a second one 1.6 m aft of it: the user's Bliss in the editor, 2026-12-02,
    # docs/editor/2026-12-02-185817, "put another speaker where I marked on my screenshot". Between them the old couple twists.)
    put(6, 116.2 - 26 / 48, "speaker-stand-bg")
    put(6, 117.27, "speaker-stand-bg")
    put(6, 121.3, "dj-booth-bg")
    # The Gift Shops and the Perspectives Photo Studio.
    # (Even gaps, with deck 6's basket of beach towels between the dress stand and the counter: the user, 2026-12-02, "so
    # that all of them have similar spacing between them". Then 9 px, the row 12 px short of the midships trunk's door's
    # card reader and 12 px short of the Photo Studio's photographer's back where the user stood, 131.67 m: their D8,
    # "Move every prop to the left, to make space for the photographer ... reduce the spacing between the props, so that
    # they don't cover the checkpoint door with its card reader". The dress rack, the last of the row at 130.6042 m, is
    # waded through since that day, a thing of the world's: `WADES` `haz_rack_6` in tools/population.py.)
    put(6, 126.3542, "shop-shelves-bg")
    put(6, 127.2083, "mannequin-bg")
    put(6, 128.7292, "jewellery-counter-bg")
    put(6, 129.5208, "till-bg")
    put(6, 133.6, "photo-backdrop-bg")
    put(6, 132.2, "softbox-bg")
    put(6, 135.0, "softbox-bg", flip=True)
    put(6, 134.3, "camera-tripod-bg", flip=True)
    # The Windjammer Bar (the user's photos): dark green walls, a coffered mahogany ceiling with
    # brass lamps, a plank floor; the ship's wheel and the captain on the walls; teal club chairs
    # round a bar table; the back bar and its counter with tan stools; the chesterfield sofa under
    # a green lamp; the lit cabinet with a model ship, by the gallery as in her photo.
    decor("windjammer-ceiling", "coffers", exact_x(136), exact_x(150), deck=6)
    add(point("sign-windjammer", "sign", exact_x(137.4), floor_y(6) - 100,
              [prop("text", "Windjammer Bar"), prop("style", "plaque")]))
    put(6, 136.8, "ships-wheel-bg", 50)
    around(6, 139.6, "bar-table-bg", "club-chair-side-bg")
    put(6, 139.6, "green-lamp-bg", height("bar-table-bg"))
    # (The bar 0.5 m forward, the user, 2026-12-01: "Let's also shift the bar with the bar stools a bit to the left",
    # with the blues guitarist between it and the sofa: part 11's third round, step 5.)
    put(6, 142.1, "back-bar-bg")
    put(6, 142.1, "bar-counter-bg")
    for m in (141.1, 142.1, 143.1):
        put(6, m, "tan-bar-stool-bg")
    put(6, 146.0, "chesterfield-sofa-bg")
    put(6, 146.0, "captain-portrait-bg", 50)
    put(6, 147.6, "bar-table-bg")
    put(6, 147.6, "green-lamp-bg", height("bar-table-bg"))
    put(6, 149.1, "ship-cabinet-bg")
    for m in (139.6, 146.0):
        put(6, m, "brass-ceiling-lamp-bg", DECK_PITCH - TILE - height("brass-ceiling-lamp-bg"))
    # The Photo Gallery: white walls, its name in big grey letters, the ship's photographers'
    # pictures in two rows.
    decor("gallery-name", "lettering", exact_x(155), exact_x(155), deck=6, text="PHOTO GALLERY")
    # (The upper one of the last column, 158.8 m, is the cat photo, the world's: `sec_cat_photo`, src/world/catphoto.js. The
    # last two columns swapped for it, the user, 2026-12-06: "placing the one with Bumbot on the right", where the
    # gallery's browsers do not come.)
    for i, m in enumerate((151.2, 152.6, 154.0, 156.0, 158.8, 157.4)):
        put(6, m, ("photo-couple-bg", "photo-sunset-bg", "photo-family-bg")[i % 3], 44)
        if m != 158.8:
            put(6, m, ("photo-family-bg", "photo-couple-bg", "photo-sunset-bg")[i % 3], 72)
    put(6, 155.0, "leaflet-stand-bg")
    # The Library (the user's photos): lit dark-wood bookcases with glass doors, the red-and-white
    # striped carpet, red reading chairs round lamp tables, a chess table, a writing desk.
    for m in (164.2, 165.5, 170.6, 171.9, 177.2, 178.5, 183.4, 189.4, 190.7):
        put(6, m, "bookcase-bg")
    # Its three reading tables, an armchair each side: the chairs in full colours, each a seat she reads in (plan-the-rest
    # §2.3b, the user, 2026-11-21: `LIBRARY["tables"]`, the world builder's `library.chairs`); the tables stay background.
    for m in LIBRARY["tables"]:
        around(6, m, "reading-table-bg", "reading-chair")
    around(6, 187.9, "chess-table-bg", "chair-bg")
    put(6, 191.9, "desk-bg")
    put(6, 191.9, "bankers-lamp-bg", height("desk-bg"))
    put(6, 192.55, "chair-bg", flip=True)
    put(6, 184.6, "globe-bg")
    # The Stardust Lounge: deep navy, a red carpet, rows of red velvet seats facing the stage aft,
    # the stage with its red curtains, spotlights and the band's instruments.
    decor("stardust-entrance", "marquee", exact_x(203.4), exact_x(203.4), deck=6, text="STARDUST LOUNGE")
    decor("stardust-stage", "stage", col(STAGE) * TILE, stage_end_col() * TILE, deck=6)

    # (The user, 2026-11-19: "Fill much more chairs with people, randomly": about half the empty seats have one of
    # the ten others in them, the same each build.)
    fill = random.Random(2026)
    # (No one beside their own double, the user, 2026-11-23: "two identical women next to each other". A sitter
    # the same as the seat before is swapped for another by a draw of its own, so the rest stay where they were.)
    other, last, decks = random.Random(1123), {}, {}
    AUDIENCE_N = 18                 # (the theatre's seated people: tools/build_ship_art.py)
    USHER_SEATS = (218.95, 219.9)   # (deck 6's usher's second stop: someone sits either side, docs/plan-the-rest.md N3)
    SELLER_SEATS = (210.85, 216.54)  # (deck 7's popsicle seller's two guests, row 91, 2026-12-05: never dealt empty)
    # (Row 93, 2026-12-06, the user: "clear the two seats, one on each side of the line" (AK): the old man and the boy either
    # side of the empty seat at 227.0 m leave theirs, three empty seats in a row; still dealt, their draws thrown away, so that
    # every other sitter is the one the user approved.)
    CLEARED_7 = (226.05, 227.95)

    def seat(deck, k, m=None, keep=False):
        # (Not beside the balcony's lighting booth door, 206.1 m: its plate is at a sitter's head. The door is at 241.65 m
        # since 2026-12-05; this still reads the seats' old places, `m0` in the balcony's loop, so that the deal is as it was.)
        if deck == 7 and m is not None and abs(m - 206.1) < 1.2:
            last[deck] = None
            return "theatre-seat-side-w6"
        # (2026-12-02, the user: "more diversity ... adding more seaters and also shuffling them better": eighteen people,
        # dealt like a shuffled deck, each seated once before anyone repeats (a new deck never starting with the last
        # one's end), about 70% of the free seats.)
        # (Never empty: the seats at the theatre usher's stops, the faces her torch lights (deck 6's N3, 218.96 and 219.9 m;
        # her first stop is between the two named sitters); the user, 2026-12-02: "The current obstacles are not broken
        # by this filling, correct?".)
        held = keep or (deck == 6 and m is not None and any(abs(m - s) < 0.1 for s in USHER_SEATS))
        if fill.random() >= 0.70 and not held:
            return "theatre-seat-side-w6"
        deck_ = decks.setdefault(deck, [])
        if not deck_:
            deck_.extend(range(AUDIENCE_N))
            other.shuffle(deck_)
            if deck_[0] == last.get(deck):
                deck_.append(deck_.pop(0))
        who = deck_.pop(0)
        last[deck] = who
        return f"audience-{who}-w6"
    # (The user, 2026-11-19: the seats are the empty side-on seat the audience sit in, not the half-turned
    # one, none where one of them sits (their picture has its own); the stage's and the seats' pieces only
    # lightly washed, `-lt`. Since 2026-11-24 at 6%, `-w6`, the new stage's picture at 12%: the user, "everything
    # meets in the middle".)
    # (A seat given since the deal to a person of their own, deck 6's second popcorn guest at 233.2 m (2026-12-02): still
    # dealt, its draw thrown away, so that every other seat keeps the sitter the user approved.)
    dealt_through = (233.2,)
    # (The popcorn man's seat, 226.54 m, his till 2026-12-05 (he is on the balcony now): an empty seat, with no draw, as
    # while he sat in it, so that the deal is as it was.)
    vacated = (226.54,)
    for k in range(int((238.4 - 206.6) / 0.95) + 1):
        m = 206.6 + k * 0.95
        if any(abs(m - s) < 0.1 for s in dealt_through):
            seat(6, k, m)
        elif any(abs(m - s) < 0.1 for s in vacated):
            put(6, m, "theatre-seat-side-w6")
        elif all(abs(m - s) > 0.3 for s in AUDIENCE[6]):
            put(6, m, seat(6, k, m))
    # (The stage's own things are in its picture since 2026-11-24, tools/build_stage.py: the drum kit redrawn in its
    # light; the mic stand, the guitar and the grand piano gone, the user: "remove the piano".)
    put(6, 243.2, "speaker-stack-w6")

    # Deck 7, after NCL's plan and the user's photos (§5.3). Clear of the Hotel trunk's door (118).
    def plaque(name, m, text):
        add(point(name, "sign", exact_x(m), floor_y(7) - 100, [prop("text", text), prop("style", "plaque")]))

    # Deck 11's open front: its white bulwark and glass windscreen in front of her (the user): she
    # is hidden behind the white, seen through the glass.
    fa, fb = front_bulwark_11()
    add(area("bulwark-11", "bulwark", fa, floor_y(11), fb - fa, 0))
    # Deck 11's pool deck: glass walls in white frames all along it, from its floor up to deck 12's,
    # behind everything on the deck (the user's photo from deck 12, 2026-11-07).
    for i, (a, b) in enumerate(glass_walls_11()):
        add(area(f"glass-wall-11-{i}", "glasswall", a, floor_y(11), b - a, 0))
    # The Great Outdoors: a glass railing on the far side instead, behind everything, so it stays
    # while she is out there (the user, 2026-11-07).
    for i, (a, b) in enumerate(glass_walls_11("terrace")):
        add(area(f"rail-11-{i}", "glasswall", a, floor_y(11), b - a, 0, [prop("style", "railing")]))
    # Deck 12's tall glass wall, behind everything on it (the user, 2026-12-14).
    for i, (a, b) in enumerate(glass_walls_12()):
        add(area(f"glass-wall-12-{i}", "glasswall", a, floor_y(12), b - a, 0,
                 [prop("style", "tall"), prop("height", GLASS_WALL_12["height"], "int"), prop("bay", GLASS_WALL_12["bay"], "int")]))
    # Deck 12's open front, the Spinnaker's balcony: a bulwark and windscreen in front of her too (the user, 2026-11-07).
    fa, fb = front_bulwark_12()
    add(area("bulwark-12", "bulwark", fa, floor_y(12), fb - fa, 0, [prop("glass", WINDSCREEN_ROWS * TILE, "int")]))
    # The end walls she passes behind: deck 7's front, to the mooring deck; deck 8's two ends.
    for deck, wa, wb in end_walls():
        end = "fore" if metres(wa) < sum(EXTENT[deck]) / 2 else "aft"
        add(area(f"end-wall-{deck}-{end}", "endwall", wa * TILE, floor_y(deck), (wb - wa) * TILE, 0,
                 [prop("lock", lock_text(END_WALL_LOCKS.get((deck, end))))]))
    # Splash Academy: sunny walls, a blue carpet with coloured dots, toys, a play kitchen, low tables.
    plaque("sign-splash", 24.6, "Splash Academy")
    put(7, 24.0, "kids-bookshelf-bg")
    put(7, 26.4, "play-kitchen-bg")
    for m in (29.0, 41.2):
        # (Both 2 px lower: the user, 2026-11-27.)
        around(7, m, "kids-table-bg", "kids-chair-bg", dy=-2)
        put(7, m, "kids-drawing-bg", 52)
    # (The pillow fort is across the room at 30.8-34.4 m, tools/population.py: the rocking horse,
    # the toy box and the blocks moved out of its way.)
    put(7, 39.95, "rocking-horse-bg")
    put(7, 44.3, "toy-box-bg")
    put(7, 37.15, "toy-blocks-bg")
    put(7, 36.0, "beanbags-bg")
    put(7, 36.0, "pin-map-bg", 54)
    put(7, 38.0, "teddy-bg", -1)          # (1 px lower: the user, 2026-11-27)
    put(7, 39.2, "toy-train-bg")
    put(7, 43.6, "cactus-bg")
    # Entourage, the teen club: deep teal, a dark carpet with neon specks, games.
    decor("entourage-doorway", "doorway", exact_x(45), exact_x(45), deck=7, text="Entourage")
    # (Its pieces washed only slightly, as the gym's and the theatre's: the user, 2026-11-20.)
    put(7, 48.4, "tv-console-lt")
    # (49.3-53.7 m: the ball pit, src/world/bow.js.)
    put(7, 54.6, "foosball-lt")
    put(7, 58.2, "air-hockey-lt")
    # (From the table aft redecorated round its drone and its vending machine, deck 7's play-test, 3, the user, 2026-12-07:
    # the machine, the rings, the TV, the pilot in her beanbag and the wall's neon are src/world/entourage.js; a snack table
    # and two stools, a beanbag 1 px low. The dartboard, the arcade cabinet, the small machine, the TV, the plant out.)
    put(7, 63.9, "bar-table-lt")
    put(7, 63.2, "chrome-stool-lt")
    put(7, 64.6, "chrome-stool-lt")
    put(7, 68.4, "beanbag-blue-lt", -1)
    # The atrium on deck 7 (the user's photos): burl-wood panels behind the side walk, covered in
    # the ports' plaques, a ship's wheel and paintings among them.
    plaques = ["plaque-shield", "plaque-medallion", "certificate", "plaque-lighthouse", "plaque-crown",
               "plaque-red", "welcome-card", "painting-harbour", "ships-wheel"]
    k = 0
    for a, b in ((82.9, 86.5), (97.3, 101.0)):
        decor(f"plaque-wall-{a}", "burlpanel", exact_x(a), exact_x(b), deck=7)
        for m in [a + 0.45 + i * 0.68 for i in range(int((b - a - 0.4) / 0.68))]:
            for dy in (44, 80):
                # (The forward wall's certificate, 84.03 m low, is the photo slot `pic_plaque`: the user's watercolour
                # in its place, 2026-12-06; the count goes on, so the rest stay as they were.)
                name = "plaque-reader" if abs(m - 84.03) < 0.01 and dy == 44 else plaques[k % len(plaques)]
                put(7, m, name + "-bg", dy)
                k += 1
    # Magnum's Champagne & Whiskey Bar: dark wood, the back bar and chrome stools, leather club
    # chairs round marble tables, art-deco lamps.
    plaque("sign-magnums", 111.4, "Magnum's")
    put(7, 113.6, "back-bar-bg")
    put(7, 113.6, "bar-counter-bg")
    for m in (112.6, 113.6, 114.6):
        put(7, m, "chrome-stool-bg")
    for m, painting in ((121.2, "painting-sea-bg"), (125.6, "painting-flowers-bg")):
        # (Made again for the sitters facing us, row 32, the user, 2026-12-06: a bigger chair and table; the three seats
        # taken are the sitters' own pictures, each with its chair (`MAGNUMS_SITTERS` in tools/population.py), so only the
        # forward table's aft chair is put; the lamp "in the middle of the table's surface", 5 px under the top's back
        # edge; the paintings 8 px higher, clear of its shade.)
        around(7, m, "cocktail-table-bg", "club-armchair-bg", sides=(False, m == 121.2))
        put(7, m, "deco-lamp-bg", height("cocktail-table-bg") - 5)
        put(7, m, painting, 60)
        put(7, m, "brass-ceiling-lamp-bg", DECK_PITCH - TILE - height("brass-ceiling-lamp-bg"))
    # (The decanter that stood on the floor at 128.6 m taken out, the user, 2026-12-05: "remove this huge bottle from the floor".)
    # The Art Gallery: white, paintings on the walls and on easels, benches, a dancer in marble,
    # spotlights on a track.
    # (Its back is one picture since 2026-12-18, the user's 7N: the sage walls, the pictures under their lamps, the niches and the name on its plate, `roompicture`,
    # tools/build_artgallery.py: the six small pictures, the four spotlights and the old plate went into it. What stands here stands before it.)
    for m, easel in ((132.4, "easel-captain-bg"), (147.4, "easel-sunset-bg")):    # (and the cat's, `prop_cat_painting`, 140 m)
        put(7, m, easel)
    for m in (135.9, 143.7):
        put(7, m, "gallery-bench-bg")
    put(7, 138.8, "dancer-statue-bg")
    put(7, 149.2, "bronze-sculpture-bg")
    # The Sun Club Casino: rows of slot machines, the roulette and the card table, a jackpot sign, the ATM.
    # (Made again after the ship's own, the user, 2026-12-19: its back one picture, its name on it, `roompicture`, tools/build_casino.py, 7W, each bay's
    # middle the middle of what stands here: a piece moved here is moved there (`PIL` in assets/source/casino/walls.py); the tables and their chairs, 7T.)
    decor("casino-doorway", "doorway", exact_x(150), exact_x(150), deck=7, text="")
    for m in (151.9, 153.1, 154.3, 165.6, 166.8, 168.0):
        put(7, m, "slot-pair-bg")
    put(7, 153.1, "jackpot-sign-bg", 72)
    for name, x, turned in (("chair", 8026.5, False), ("chair", 8123.5, True), ("roulette", 8076, False), ("chair", 8237.5, False), ("chair", 8312.5, True), ("blackjack", 8275.5, False)):
        put(7, 0, f"cs-{name}-bg", flip=turned, x=x)
    put(7, 170.6, "atm-bg")
    # Tradewinds duty-free.
    # (Its back is one picture since 2026-12-18, the user's 7F: the cherry wood, the lit cabinets, the clothes and the name on its board, `roompicture`,
    # tools/build_tradewinds.py. What stands here stands before it; the tall glass shelves at 177.3 m went, lost against the wall's own.)
    # Each thing under the cabinet it belongs to (the user, 2026-12-18: "repopulate it with the props that make sense both visually and in terms of placement", 7J;
    # assets/source/tradewinds/props.py): the testers' table, the shopper at it; folded T-shirts and a mannequin under the clothes; crates under the bottles; the checkout under
    # the board; the sunglasses, the basket with its tangerine and the hats under the clothes aft; the jewellery case and two suitcases under the handbags. They were nine small
    # stands. Clear of them in front: the duty-free carton on its cart, 180.5 m (row 31).
    for name, px in (("perfume", 44), ("tees", 155), ("mannequin", 206), ("crates", 240), ("checkout", 332), ("glasses", 474), ("hats", 544), ("showcase", 597.5), ("luggage", 652)):
        put(7, 0, f"tw-{name}-bg", x=exact_x(172) + px)
    put(7, 182.7, "shop-basket-bg")
    # The Arcade: night blue. Made over, 2026-12-07 (the user: "it looks awful and holds nothing of interest"; tools/build_arcade.py):
    # two bright cabinets, `amb_teen` at the first, a claw machine, an eighties sunset on the wall; its old cabinets (one of them
    # through the glass door) and the pinball out.
    decor("arcade-doorway", "doorway", exact_x(186), exact_x(186), deck=7, text="Arcade")
    # (The aft checkpoint's door stands at 189.15 m, a clear metre each side: its second cabinet out, the claw
    # machine and the rest a metre aft; plan-the-rest §7e.)
    put(7, 191.65, "arcade-sunset", 72)
    put(7, 187.0, "arcade-space")
    # (The claw machine is its own picture since 2026-12-09: `CLAW_MACHINES` in tools/population.py, src/world/claw.js.)
    put(7, 190.9, "arcade-race")
    # The Stardust Lounge's balcony: rows of red seats down to the railing over the stage.
    decor("balcony-doorway", "doorway", exact_x(202), exact_x(202), deck=7, text="Stardust Lounge Balcony")
    # (2026-12-05, the user: the lighting booth's door from the balcony's forward end (206.1 m, where no seat stood, k 2) to
    # its aft end by the parapet (241.65 m), "shift the chair rows back so that there won't be any empty space", then
    # "remove one seat row": each seat aft of the old door one seat forward, the one before the last (k 39) taken out and
    # the last, the empty one with the massage pad, in its place (240.3 m). Each seat is dealt as at its old place `m0`
    # (the deal's rules read it), so every sitter is the one the user approved; the named two (AUDIENCE) moved with them.)
    for k in range(int((STAGE - 1.6 - 204.2) / 0.95) + 1):
        m0 = 204.2 + k * 0.95
        m = m0 if k < 2 else 204.2 + (k - 1) * 0.95 if k < 40 else 204.2 + (k - 2) * 0.95
        if k != 2 and all(abs(m - s) > 0.3 for s in AUDIENCE[7]):
            sitter = seat(7, k, m0, keep=any(abs(m - s) < 0.1 for s in SELLER_SEATS))
            if any(abs(m - s) < 0.1 for s in CLEARED_7):
                sitter = "theatre-seat-side-w6"
            if k != 39:
                put(7, m, sitter)
        elif k == 0:
            # (The first seat, the popcorn man's since 2026-12-05 (`amb_audience_3`): still dealt, its draw thrown away,
            # as deck 6's second popcorn guest's, so that every other sitter is the one the user approved.)
            seat(7, k, m0)
    # Its front over the stage, seen end-on: a velvet-padded parapet with a brass rail, as tall as
    # the solid railing she hops (the tile itself is invisible).
    put(7, 0, "balcony-front", x=(col(STAGE) - 1) * TILE + TILE // 2)
    for a, b in ((110, 150), (150, 194)):
        decor(f"downlights-7-{a}", "downlights", x_of(a), x_of(b), deck=7)

    # Decks 8-10, cabins fore and aft and the atrium between (NCL's plan; the user's photos of deck 8,
    # 2026-11-06; decks 9 and 10 are like it, the user remembers).
    # The lobbies: the deck's directory board, blue in a brass frame, and an exit sign over the stairs.
    for deck in (8, 9, 10):
        for core, (a, _) in CORES.items():
            # On the first panel (px 11 to 49 of the hall), at its aft edge where a card reader is at its forward one (decks 9
            # and 10 forward); on the second where a door swings into the hall over the first (its leaf 28 px).
            x = col(a) * TILE + (63 if swings_in(deck, a) else 23 if (DOOR_LOCKS.get((deck, a)) or [""])[0] == "card" else 17)
            add(area(f"directory-{deck}-{core}", "decor", x, floor_y(deck), 26, 0, [prop("kind", "directory")]))
            # (Over the stairs' lower end's side of the hall: deck 9's flight comes down where the others' go up.)
            put(deck, 0, "exit-sign-bg", 112, x=col(a) * TILE + (14 if deck % 2 else 5) * TILE)
        # The atrium's walk: downlights and a warm cove along its ceiling (deck 10's is the dome:
        # the cove only), and paintings on its cream walls, clear of the pillars, the staircase and
        # the glass elevator.
        if deck != 10:
            decor(f"downlights-{deck}-atrium", "downlights", x_of(ATRIUM["span"][0]), x_of(ATRIUM["span"][1]), deck=deck)
        decor(f"cove-{deck}-atrium", "cove", x_of(ATRIUM["span"][0]), x_of(ATRIUM["span"][1]), deck=deck)
    for m, painting in ((83.6, "painting-harbour-bg"), (99.0, "painting-sea-bg"), (100.6, "painting-blue-bg")):
        put(8, m, painting, 50)
    for m, painting in ((83.6, "painting-ship-bg"), (99.0, "painting-flowers-bg"), (100.6, "painting-abstract-bg")):
        put(9, m, painting, 50)
    for m, painting in ((83.6, "painting-sea-bg"), (100.6, "painting-harbour-bg")):
        put(10, m, painting, 50)
    # Cabin 8206, the user's own (OUR_CABIN): its open door is placed with the corridor's doors.

    # Deck 10's bridge (§5.3; a PixelLab sheet, bridge-1, 2026-11-06): the consoles, the helm and the
    # engine telegraph forward, the captain's and an
    # officer's chair, the compass binnacle, the radar and the chart display, the chart table and
    # the alarm panel; screens and the clock with its barometer on the wall under the side windows.
    # (Its inside starts about 28.5 m: the deck's front 3 m are the ship's structure.)
    # (Near-catch 6 remade, 2026-11-25, docs/near-catch-6-remake-log.md: the console 44 px aft of where it stood, clear
    # of the escape hatch's ladder; the helm 84 px aft, where she is taken; the alarm panel's cabinet gone: the alarm
    # station that stands for it, hard against the console's aft end, is the game's own piece, tools/build_bridge.py.)
    for m, frame in ((30.216667, "bridge-console"), (32.3, "helm-console"),
                     (33.4, "captain-chair"), (34.5, "binnacle"), (35.5, "radar-pedestal"),
                     (36.5, "ecdis-stand"), (37.8, "chart-table"), (38.95, "engine-telegraph")):
        put(10, m, frame + "-bg")
    put(10, 33.7, "clock-barometer-bg", 62)
    put(10, 38.6, "bridge-monitors-bg", 74)
    # Its back wall, across the deck, with the crew door: the game draws it and opens it with E.
    add(point("spa-door", "bulkhead", exact_x(SPA_WALL_M), floor_y(11), [
        prop("x0", col(EXTENT[11][0]) * TILE, "int"), prop("key", "11:spa"), prop("text", "SPA & SALON"),
        prop("leaf", "door-deck"), prop("colour", "#0b5e65"), prop("lock", lock_text(DOOR_LOCKS.get((11, SPA_WALL_M))))]))
    add(point("bridge-door", "bulkhead", exact_x(BRIDGE_WALL_M), floor_y(10), [
        prop("x0", col(EXTENT[10][0]) * TILE, "int"), prop("key", "10:bridge"), prop("text", "BRIDGE"),
        prop("sub", "CREW ONLY"), prop("lock", lock_text(DOOR_LOCKS.get((10, BRIDGE_WALL_M)))),
        prop("sign_up", 2, "int")]))   # (its sign 2 px higher, the user, 2026-11-26)

    # Deck 11, after NCL's plan and the user's photos (2026-11-06; three PixelLab sheets, tall-3,
    # tall-4 and props-6, 30 generations). Bow to stern.
    def at11(m, frame, dy=0, flip=False):
        put(11, m, frame + "-bg", dy, flip)

    # The spa: its reception, the massage and sauna rooms, the salon, the aerobics studio, opening one
    # into the next at wood posts with brass plaques; she comes in from the forward lobby.
    # (Each plaque names the room aft of its post, as on deck 7; the reception's is on its wall.)
    for m, text in ((40, "Massage & Sauna"), (55, "Salon"), (65, "Aerobics")):
        decor(f"spa-doorway-{m}", "doorway", exact_x(m), exact_x(m), deck=11, text=text)
    add(point("sign-spa", "sign", exact_x(35.2), floor_y(11) - 100, [prop("text", "Spa & Salon"), prop("style", "plaque")]))
    # The reception redecorated (the user, 2026-12-15: 11DX "but the picture from now", 11EA; `assets/source/ship/spa-reception/README.md`): each piece's
    # middle in px as approved; the cucumber water in a dispenser on a cabinet of its own (the jug stood on the floor, "a mug placed on the floor").
    for x, frame, up in ((2101.5, "bamboo-box", 0), (2183, "spa-counter", 0), (2264, "spa-towel-cabinet", 0), (2264, "painting-flowers", 62), (2337.5, "spa-drinks", 0)):
        put(11, 0, frame + "-bg", up, x=x)
    # The two massage tables and the round side table between them with its candle on the middle of its top, remade
    # (the user, 2026-11-22; tools/build_ship_art.py). The masseuse and her guest: tools/population.py.
    at11(42.2, "massage-table")
    at11(43.8, "side-table")
    at11(43.8, "spa-candle", height("side-table-bg") - ON_SIDE_TABLE)
    at11(45.45, "massage-table")
    at11(47.2, "bathrobe", 34)
    at11(47.2, "spa-slippers")
    at11(53.6, "bathrobe", 34)          # and one by the sauna's far door (the user)
    at11(53.6, "spa-slippers")
    decor("sauna-11", "sauna", exact_x(47.9), exact_x(52.9), deck=11)
    # (The first one's middle under the massage's guest as she sits, `MASSAGE.bench` in src/config.js; the new ones, 2026-12-15.)
    for x in (2858, 2913):
        put(11, 0, "sauna-bench-bg", x=x)
    at11(51.7, "sauna-stove")
    # Its ends: cedar walls across the deck, a glass door in each opening into it with E.
    for m, swing in ((47.9, 1), (52.9, -1)):
        add(point(f"sauna-door-{m}", "bulkhead", exact_x(m) + swing * 3, floor_y(11), [
            prop("leaf", "glass"), prop("width", 6, "int"), prop("swing", swing, "int"), prop("wall", "#6e3a22")]))
    # The salon, made again (the user, 2026-12-15; tools/build_salon.py), each piece's middle in px as approved: two dressing tables, the forward one
    # turned with the stylist and his client at it (`amb_wrong_colour`), the empty chair at the aft one (swapped, the user, the same day); the manicure table; by the doorway, turned from it, the hood dryer with its chair (`haz_sneezer` sits in it).
    for x, frame, flip in ((3216.5, "salon-station", True), (3355.5, "salon-station", False), (3351, "salon-chair", False), (3469, "manicure-table", False), (3557, "hood-dryer", False)):
        put(11, 0, frame + "-bg", x=x, flip=flip)
    # (The aerobics studio washed only slightly, as the gym and the theatre: the user, 2026-11-20.)
    # Redecorated (the user, 2026-12-17: "too white", 11EJ): its back is one picture with four windows on the sea and the wall bars (tools/build_aerobics.py,
    # `roompicture`); the mats 20 px forward, as near as the glass door's open leaf lets them; the small things off the floor onto a low shelf; the step class,
    # one now (`amb_stepper_a`), the man with the elastic band (`haz_band_11`). The cooler is clear of the aft glass door's open leaf, 3986 to 4026.
    put(11, 0, "yoga-rack-lt", x=3657)
    put(11, 0, "gym-shelf-lt", x=3889)
    put(11, 0, "water-dispenser-lt", x=3975)
    # The fitness centre over the atrium's dome, redecorated after the user's photo of the real one (2026-12-17, 11EQ): its back is one picture, columns between tall
    # windows, panelling, mirrors (tools/build_gym.py, `roompicture`); the silver weight machine where the second bike was; the dumbbells forward, where the weight
    # bench was: its barbell is the man's now (`BARBELLS` in tools/population.py).
    for x, frame in ((4531, "treadmill"), (4637, "treadmill"), (4742, "treadmill"), (4838, "exercise-bike"), (4927, "gym-stack"), (5021, "cross-trainer"),
                     (5126, "rowing-machine"), (5214, "dumbbell-rack")):
        # (Washed only slightly, as the theatre's: the user, 2026-11-20.)
        put(11, 0, frame + "-lt", x=x)
    # The pool deck (the user's photos): the giant chess set, sun loungers and parasols, the hot tub
    # between the two pools, ladders into them, the towel cart and a shower, Topsiders' bar.
    decor("chess-11", "chess", exact_x(110.4), exact_x(114.4), deck=11)
    # Over it, white pipes on tall blue posts (the user's photo from deck 12).
    decor("pergola-11", "pergola", exact_x(110.1), exact_x(114.9), deck=11)
    # (By the first pool, at 116.43, the two ladies at their towel, a lounger behind them: population, `TOWELWARS`.)
    # (The one at 141.4 m went: the pool attendant's hut moved aft onto the wood; the one at 144.6 to the middle of the
    # gap between the hut and the security officer, the parasol over it: the user, 2026-11-26.)
    # (The first one aft of the parasol since 2026-12-18, mirrored: the kid sleeps in it, `LIDO["chair"]`.)
    put(11, 0, "sunlounger-bg", x=LIDO["chair"], flip=True)
    at11(147.8, "sunlounger")
    at11(143.0, "parasol")
    at11(132.96, "hot-tub")      # (22 px aft of where it first stood: the drain lever's throw, tools/population.py `LIDO`)
    decor("hot-tub-canopy", "canopy", exact_x(131.1), exact_x(133.9), deck=11)
    for m, flip in ((119.5, False), (139.5, True)):
        at11(m, "pool-ladder", -15, flip=flip)   # feet in the water, within deck 11's slab (not into deck 10); 3 px lower than at first (the user, 2026-11-24)
    at11(150.0, "towel-cart")
    at11(151.8, "pool-shower")
    decor("shower-box", "showerbox", exact_x(151.1), exact_x(152.5), deck=11)
    at11(154.5, "planter-palm")      # (clear of the wet patch and its deck chair: docs/population.md)
    at11(155.8, "pool-bar")
    at11(157.6, "chalkboard")
    at11(158.8, "planter-palm")
    # The Garden Café (the user's photos): the buffet counters, light wood tables with light blue
    # chairs, a painting between the windows, the Ice Cream Bar, window seats at round white tables
    # in beige armchairs, a fish on one of the tables.
    decor("cafe-doorway", "doorway", exact_x(160), exact_x(160), deck=11, text="Garden Café")
    # (The last run ends short of the checkpoint's crew door at 193.4 m: plan-the-rest §7e.)
    # (Five panes at each end, none along the stalls since 2026-12-14: the serving wall stands there, `cafewall` below.)
    for a, b in ((163.0, 169.8), (185.117, 191.85)):
        add(area(f"cafe-windows-{a}", "decor", exact_x(a), floor_y(11) - 104, exact_x(b) - exact_x(a), 56,
                 [prop("kind", "bridgewindows")]))
    at11(182.5, "painting-abstract", 66)
    # **The buffet with its stalls** (the user, 2026-12-14, from a mock-up of the whole room, 11AN; part 11's row 34; after their photo of the room inside;
    # tools/build_cafe.py): along a wall of grey-green tiles with a lit strip under its ceiling, five stalls under hanging green signs, the trays' stand
    # forward of them and an oak and lattice-glass screen at each end. The six come out from behind the forward one with their trays, go aft along the stalls
    # and in behind the aft one (the whole room mirrored the same day, the user's 11BA, so that she comes in by Washie and the trays), to the tables: population `BUFFET`, src/world/buffet.js (the screens are drawn by the ship scene, over them).
    stalls = [(BUFFET["first"] + i * BUFFET["pitch"], name) for i, name in enumerate(BUFFET["stalls"])]
    decor("cafe-wall", "cafewall", *BUFFET["wall"], deck=11, screens=",".join(str(x) for x in BUFFET["screens"]),
          screen=wash_frame("cafe-screen-bg", 11, 170), signs="|".join(f"{x}:{BUFFET['stalls'][n]}" for x, n in stalls))
    for x, name in stalls:
        put(11, 0, f"cafe-stall-{name}-bg", x=x, flip=True)
    put(11, 0, "cafe-trays-bg", x=BUFFET["trays"], flip=True)
    # Its tables and chairs in profile (the user: "the chairs and the tables have to be in profile", "Put the same tables and chairs also in the aft part"),
    # the aft two in place of the round patio sets. The big man's chair 3 px forward, as he sits in it (the two diners: population `DINERS`); their tables'
    # coffee cups gave way to their plates.
    cafe_chair = dict(gap=26)
    man, lady = (DINERS[k][1] for k in ("amb_diner_man", "amb_diner_lady"))
    put(11, 0, "cafe-chair-side-bg", x=exact_x(man) + 29, flip=True)
    around(11, man, "cafe-table-side-bg", "cafe-chair-side-bg", sides=(True, False), **cafe_chair)
    around(11, lady, "cafe-table-side-bg", "cafe-chair-side-bg", **cafe_chair)
    around(11, 187.25, "cafe-table-side-bg", "cafe-chair-side-bg", sides=(True, False), **cafe_chair)
    put(11, 187.25, "fish-lemon-bg", height("cafe-table-side-bg"), flip=True)
    # (30 px forward of where it stood, the cold room's door aft of it, both between the windows: the user, 2026-11-24.)
    at11(171.625, "ice-cream-counter", flip=True)
    at11(171.625, "ice-cream-sign", 56, flip=True)
    # (The last a metre forward, out of the checkpoint's door: plan-the-rest §7e.)
    for m in (164.2, 166.8):
        around(11, m, "cafe-table-side-bg", "cafe-chair-side-bg", **cafe_chair)
    # (Their juices gave way to the boy's sundae and the dieter's hand, population `DINERS`; the green fruit bowl with two tangerines stands on the aft one,
    # population `SEATS`; plan-the-rest §7d, the user, 2026-11-25.)
    decor("downlights-11-cafe", "downlights", x_of(160), x_of(194), deck=11)
    decor("downlights-11-gym", "downlights", x_of(82), x_of(102), deck=11)
    # The Sports Bar, inside by the aft lobby: one picture, closed and open (src/world/sportsbar.js; the user's photos, 2026-12-15).
    decor("sports-doorway", "doorway", exact_x(202), exact_x(202), deck=11, text="Sports Bar")
    # The Great Outdoors, open aft: the self-service station first, the coffee machines and the soft
    # serve ice cream machine (the finale's place in §4's first plan, to be decided later); then
    # round beige tables and armchairs, parasols where the sky is open, palms.
    # (Its plaque hangs from the ceiling on cords: with deck 12 ending at 220 m the sky is behind it.)
    decor("outdoors-doorway", "doorway", exact_x(210), exact_x(210), deck=11, text="The Great Outdoors", hang="1")
    at11(211.4, "chalkboard")
    at11(212.8, "coffee-station")
    at11(214.6, "ice-cream-machine")
    at11(216.4, "juice-station")
    # (The parasol over the reader's table, taller: the user, 2026-12-15, 11CV; `haz_reader_11` stands up under it. Put before the table, so behind it, and in
    # front of the far railing, and 1 px forward of its middle: the user, the same day.)
    at11(237.0 - 1 / 48, "parasol-tall")
    # (The couple's at the last table the same, over a bare table: the user, 2026-12-15, 11DE; "That's not her iced coffee ... remove it from the table".)
    at11(241.0 - 1 / 48, "parasol-tall")
    for m in (220.0, 224.0, 228.0, 237.0, 241.0):
        around(11, m, "patio-table-bg", "patio-chair-bg")
        # (The reader's has a candle in a glass jar: the user, 2026-12-15, 11DA.)
        if m == 241.0:
            continue
        put(11, m, "table-candle-bg" if m == 237.0 else ("iced-coffee-bg", "sundae-bg", "lemonade-bg")[int(m) % 3], height("patio-table-bg") - ON_PATIO_TABLE)
    # From where deck 12 ends, a large canvas sun cover over the first tables, on two posts between
    # them (the user, 2026-11-07); the parasols beyond it, in the open sun.
    decor("sun-cover-11", "suncover", col(EXTENT[12][1]) * TILE, exact_x(233.0), deck=11,
          posts=",".join(str(exact_x(m)) for m in (226.0, 233.0)))
    at11(231.4, "planter-palm")
    at11(234.2, "planter-palm")

    # Deck 12, after NCL's plan, cruisedeckplans.com's and the user's photos (2026-11-07; three
    # PixelLab sheets, tall-5, tall-6 and props-7, 30 generations). Bow to stern.
    def at12(m, frame, dy=0, flip=False):
        put(12, m, frame + "-bg", dy, flip)

    def hang12(m, frame):
        # From the ceiling: its top against it.
        at12(m, frame, DECK_PITCH - TILE - height(frame + "-bg"))

    # A wall with a glass door between every two of the ship's indoor parts (the user, 2026-11-07):
    # all of them open with E for now; some will be locked with key cards later, with the ship's
    # areas (§6). Each swings open away from a stair lobby, into the other part.
    # (A card reader stands 20 px from its wall. One that would stand on the edge of an atrium column, 28 px wide since the
    # atrium's overhaul, is on the column's middle instead, the user, 2026-12-12: "Place the card readers where they make
    # most sense"; the strip of wall between the door and the column is 7 px, a reader 6. Decks 9 and 10, the forward door.)
    from build_atrium import COLUMNS as ATRIUM_COLUMNS
    def reader_places(deck, m):
        out = []
        for side, name in ((-1, "readerFwd"), (1, "readerAft")):
            x = exact_x(m) + side * 20
            for c in ATRIUM_COLUMNS:
                mid = exact_x(ATRIUM["span"][0]) + c
                if in_atrium(deck, metres(x // TILE)) and abs(x - mid) <= 14 + 3:
                    out.append(prop(name, mid - exact_x(m), "int"))
        return out
    for deck, m, swing in part_doors():
        lock = DOOR_LOCKS.get((deck, m))
        add(point(f"part-door-{deck}-{m:g}", "bulkhead", exact_x(m), floor_y(deck), [
            prop("leaf", "glass"), prop("frame", "steel"), prop("swing", swing, "int"),
            prop("lock", lock_text(lock))] + (reader_places(deck, m) if lock and lock[0] == "card" else [])))
    # Deck doors in the passages out to the open deck (the user): a wall across the deck, its door
    # seen from the side, E to open it, as the spa's and the sauna's.
    for deck, passages in DOOR_PASSAGES.items():
        for m, swing in passages.items():
            add(point(f"deck-door-{deck}-{m}", "bulkhead", passage_wall_col(deck, m) * TILE + TILE // 2, floor_y(deck), [
                prop("leaf", "door-deck"), prop("swing", swing, "int"), *([prop("over", True, "bool")] if (deck, m) in LEAF_OVER else [])]))
    # The Spinnaker's balcony, the curved open deck in front of the lounge (NCL's plan; the user,
    # 2026-11-07): palms behind the white bulwark (loungers were lower than it, out of sight); the
    # lounge's doors open onto it.
    for m in (35.0, 39.0, 42.8):        # clear of the lounge's door (the user)
        at12(m, "planter-palm")
    # The Spinnaker Lounge, the observation lounge: its whole back one picture over the live sea, its counter, its lamps
    # (tools/build_spinnaker.py, src/world/spinnaker.js; redecorated from the user's photos, 2026-12-15). Here only what she
    # uses: the piano (made again, 2026-12-05: its keys' end 8 px in front of where she stands to play it, `BOW["piano"]` in
    # tools/population.py) and, by it since 2026-12-15, the guitar with its amp, 2 px down (the user, 2026-11-21), where his
    # guitar pick lies. (Its two guests: `amb_lounge_her` and `_him` in tools/population.py.)
    # (The piano 1 px down: the user, 2026-12-15.)
    put(12, 0, "grand-piano-bg", -1, x=exact_x(53.02) + 8 + width("grand-piano-bg") // 2)
    put(12, 0, "bandstand-bg", -2, x=2980)
    # The kids' pool outside it, open to the sky: a splash pool sunk in the deck (the game fills
    # it; out of sight from deck 11), the slide into it, a mushroom fountain, the hot tub, toys.
    # The slide stands on the deck, the foot of its chute on the pool's rim (the user: it was off); the mushroom has no
    # water hanging from its cap (2026-12-05, `assets/source/ship/mushroom-dry/`).
    pool_a, pool_b = ALL_POOLS[-1][1:]
    at12(57.9, "bucket-spade")      # (behind the kid at the rim, 2026-12-19)
    at12(60.4, "rubber-duck-2", -4)
    put(12, 0, "kids-slide-bg", -1, x=col(pool_b) * TILE + width("kids-slide-bg") // 2)   # (1 px lower: the user, 2026-12-05)
    at12(64.7, "mushroom-fountain")
    at12(66.1, "hot-tub")
    # The Chapel lobby: the Chapel's door (CHAPEL, built by the game), the restrooms.
    add(point("chapel-room", "chapel", exact_x(CHAPEL["m"]), floor_y(12)))
    add(point("chapel", "place", exact_x(CHAPEL["m"]), floor_y(12), [prop("route", "chapel")]))
    at12(69.75, "side-table")       # (clear of the lobby's crew door at 70.7 m)
    at12(69.75, "rose-glass", height("side-table-bg") - ON_SIDE_TABLE)
    # (The restrooms' door is the room's, `restroom` in tools/population.py: the user, 2026-11-24.)
    add(point("sign-restrooms", "sign", exact_x(72.6), floor_y(12) - 84, [prop("text", "Restrooms"), prop("style", "plaque")]))
    # Champs Bar over the atrium's dome, redecorated after the real bar (the user, 2026-12-17): its whole back, its counter, its
    # sofa and its screen are one picture over the live sea (tools/build_champs.py, src/world/roompicture.js).
    # The sun deck, round the walk over the pools: loungers and a palm.
    # (The user's lounger, 2026-11-21: longer, no armrests, a long backrest; both 2 px down, the second 4 px
    # aft, as the user placed them. His folded t-shirt, thing 13, lies on the first.)
    put(12, 0, "sunlounger-long-bg", -2, x=exact_x(111.0) + 1)
    put(12, 0, "sunlounger-long-bg", -2, x=exact_x(112.8) + 5)
    at12(114.3, "planter-palm")
    # Sports: the basketball and volleyball court in its net cage, shuffleboard courts painted on
    # the deck, the golf driving net.
    decor("court-12", "court", exact_x(146.3), exact_x(155.0), deck=12)
    at12(146.9, "basketball-hoop")
    at12(154.4, "basketball-hoop", flip=True)
    at12(150.0, "basketball")
    at12(151.3, "volleyball")
    # (The lane 1.1 m longer aft since 2026-12-17, the cue rack as much further, the golf bag past the flag; the disc is the game's: src/world/shuffle.js.)
    decor("shuffle-12", "shuffle", exact_x(155.6), exact_x(160.5), deck=12)
    at12(161.0, "cue-rack")
    # (A golf driving net was tried: it read as a football goal, the user. A putting flag instead.)
    at12(163.65, "golf-bag")
    at12(162.2, "putting-flag")
    at12(163.3, "golf-balls")
    # Cagney's Steakhouse, made again round its open kitchen (the user, 2026-12-18: "It makes zero sense now", 12AV): its back is one picture
    # (`roompicture`, tools/build_cagneys.py) with its sign, its lamps, its counter and the shaft the funnel's technical ladder comes down (167.2);
    # the booth at the window and its table are the couple's own pictures (`amb_cagneys_her`, `amb_cagneys_him`). The carving trolley went.
    # The Sushi Bar, made again as the ship's own (the user, 2026-12-18: 12BE, 12BH): its back is one picture (`roompicture`,
    # tools/build_sushi.py) with its lit sign, the canopy, the striped counter and its glass case, the stools its two diners sit on
    # and the window's table. The shoji screen, the lanterns, the nigiri, the sake set, the side table and its bonsai went.
    decor("sushi-doorway", "doorway", exact_x(174), exact_x(174), deck=12, text="")
    # Teppanyaki, made again as the ship's own of today (the user, 2026-12-18: 12BO): its back is one picture (`roompicture`, tools/build_teppanyaki.py) with its lit sign, the two
    # counters under their lattice hoods and the blossom panels; the diners' chairs and plates are in their own pictures. The menu stand, the shoji screen, the lanterns, the fans, the
    # side table, the bonsai and the teapot went; the bamboo stays.
    decor("teppan-doorway", "doorway", exact_x(182), exact_x(182), deck=12, text="")
    at12(193.0, "bamboo-box")          # (its container straight on, as the spa's: the user, 2026-12-15)
    # Le Bistro and Los Lobos, redecorated after the real ones (the user, 2026-12-18, 12AK): each one's back is one picture over the
    # live sea, its name in it (tools/build_restaurants.py, src/world/roompicture.js). The table at Le Bistro's window is in its
    # couple's picture (`amb_bistro_pair`). (The pinata hangs in the way, the game's own: tools/population.py `BREAKABLES`.)
    # The aft terrace over the Great Outdoors: deck chairs by the glass windscreen.
    at12(215.6, "deck-chair")
    at12(217.4, "deck-chair")
    at12(219.0, "planter-palm")

    # The funnel (the user's photos), drawn by the game: on its white base a navy casing, an open
    # navy lattice raked back at the front, the NCL logo on its aft part, exhaust pipes and a bit of
    # white smoke.
    add(area("funnel", "funnel", x_of(FUNNEL[0]) - 8, ROOF_ROW * TILE, x_of(FUNNEL[1]) - x_of(FUNNEL[0]) + 16, 0))
    # The funnel's stairway (§6.1.10): from the roof by the ladder's top up over the casing's
    # shoulder, then up the lattice's raked front to the top (tools/build_world.py's funnel_top()).
    from build_world import funnel_top
    ft = funnel_top()
    for name, (ax, ay), (bx, by) in (("a", ft["foot"], ft["shoulder"]), ("b", ft["shoulder"], ft["head"])):
        add({"id": 0, "name": f"stairs-funnel-{name}", "type": "stairs", "x": ax, "y": ay,
             "width": 0, "height": 0, "rotation": 0, "visible": True,
             "polyline": [{"x": 0, "y": 0}, {"x": bx - ax, "y": by - ay}],
             "properties": [prop("lock", ""), prop("look", "steel")]})
    # The ship's name on the white base under the funnel (the user's photo): white on navy.
    add(area("name-board", "nameboard", exact_x(NAME_BOARD[0]), ROOF_ROW * TILE - 52,
             exact_x(NAME_BOARD[1]) - exact_x(NAME_BOARD[0]), 30, [prop("text", "NORWEGIAN SUN")]))

    # A robot vacuum patrolling the deck 4 cabin corridor (to 143 m: past it stands the climb,
    # docs/plan-three-uses.md §4.2).
    # (100 px/s, from 58: the user, 2026-11-30, of the racks of uniforms she wades through at half her speed, 70 px/s, 1.65 s
    # through both, so that one a body's length behind her as she goes in catches her inside:
    # "increase the vacuum's speed overall (all the vacuums that move at this speed now), just enough so that it could
    # overrun her at the rack".)
    add(point("vacuum-1", "vacuum", x_of(130), floor_y(4), [
        prop("minX", x_of(118), "float"), prop("maxX", x_of(143), "float"), prop("speed", 100, "float")]))
    # A second one (plan-the-rest §7f, 2): the pocket aft with the stage manager's door (232.5 m), the test of the
    # pills (region 3); it turns short of the trunk's door (240.6 m) and of the prop cart (224 m).
    add(point("vacuum-2", "vacuum", x_of(232), floor_y(4), [
        prop("minX", x_of(225.5), "float"), prop("maxX", x_of(239), "float"), prop("speed", 100, "float")]))

    return objs




def promenade():
    """Deck 6's promenade (§5.3), as one object for the game to draw and use: its span, the doors, the enclosed ends,
    the columns and the boats hanging in it (each its x and its picture: the lifeboats numbered 1 to 9 from the bow, 5
    the one she climbs into). What stands between them (davits, cables, windows, railings) is tools/build_promenade.py's."""
    deck, (a, b) = PROMENADE["deck"], PROMENADE["span"]
    number = iter((1, 3, 5, 7, 9))
    boats = []
    for m, kind in PROMENADE["boats"]:
        n = next(number) if kind.startswith("lifeboat") else 0
        boats.append(f"{exact_x(m)}:{f'lifeboat-{n}' if kind == 'lifeboat' else kind}")
    columns = [exact_x(m) for m in PROMENADE["columns"]]
    doors = [x_of(m) for m in PROMENADE["doors"]]
    for d in doors:
        assert all(abs(d - c) > 30 for c in columns), ("a promenade door behind a column", metres(d // TILE))
    return area("promenade", "promenade", x_of(a), floor_y(deck) - 2 * DECK_PITCH, x_of(b) - x_of(a), 2 * DECK_PITCH, [
        prop("floor", floor_y(deck), "int"),
        prop("doors", ",".join(map(str, doors))),
        prop("enclosed", ",".join(f"{x_of(p)}:{x_of(q)}" for p, q in PROMENADE["enclosed"])),
        prop("boats", ",".join(boats)),
        prop("columns", ",".join(map(str, columns))),
    ])


def tile_layer(layer_id, name, grid):
    return {"id": layer_id, "name": name, "type": "tilelayer", "x": 0, "y": 0, "width": COLS,
            "height": ROWS, "opacity": 1, "visible": True,
            "data": [t for row in grid for t in row]}


# The side's painted tiles (tools/shell_paint.py), after the placeholder ones in the tileset: their
# pixels, kept from the map's build for the tileset's. The tileset is laid out in rows this wide.
SHELL_TILES = []
TILESET_COLS = 128         # (64 until 2026-12-17: the side's soft patches give it thousands of tiles of its own)


def build_map():
    import shell_paint

    back, solid, ladders, exterior = build_layers()
    objs = build_objects()
    livery = next(o for o in objs if o["type"] == "livery")
    livery["properties"].append(prop("pieces", ",".join(livery_pieces(exterior, solid))))
    details = shell_details(exterior, solid)
    slopes = shell_slopes()
    # The side painted (step 11): the plating's tiles take their pixels from the picture; the parts
    # the game draws itself (the slopes, the stem's smooth edge) get theirs as marks to draw.
    picture, plating, extra = shell_paint.paint(build_ship_map_module(), exterior, solid, details, slopes)
    kinds_before = (exterior, solid)
    exterior, solid, SHELL_TILES[:], kinds = shell_paint.cut(build_ship_map_module(), picture, plating, *kinds_before,
                                                             TILE_COUNT + 1)
    cut_ids = list(EXT_CUT) + [TILE_COUNT + 1 + i for i, k in enumerate(kinds) if k in EXT_CUT]
    for i, s in enumerate(slopes):
        s["marks"] = shell_paint.marks(picture, extra == 2 + i)
    count = TILE_COUNT + len(SHELL_TILES)
    return {
        "type": "map", "version": "1.10", "tiledversion": "1.11.0", "orientation": "orthogonal",
        "renderorder": "right-down", "infinite": False, "width": COLS, "height": ROWS,
        "tilewidth": TILE, "tileheight": TILE, "nextlayerid": 6, "nextobjectid": len(objs) + 1,
        "properties": [
            {"name": "deckPitch", "type": "int", "value": DECK_PITCH},
            {"name": "hullMinX", "type": "int", "value": col(EXTENT[4][0]) * TILE},
            {"name": "hullMaxX", "type": "int", "value": col(EXTENT[4][1]) * TILE},
            {"name": "waterY", "type": "int", "value": WATER_ROW * TILE},
            {"name": "deckFloors", "type": "string", "value": json.dumps({d: FLOOR_ROW[d] for d in DECKS})},
            # (Each place's wash, for the pulse of what she can use: src/highlight.js.)
            {"name": "washLevels", "type": "string", "value": json.dumps(wash_table(exact_x))},
            {"name": "exteriorCut", "type": "string", "value": ",".join(str(t) for t in cut_ids)},
            {"name": "shellSlopes", "type": "string", "value": json.dumps(slopes)},
            {"name": "stemMarks", "type": "string", "value": json.dumps(shell_paint.marks(picture, extra == 1))},
            # The stern's counter: its smooth edge from under deck 3 to just under the waterline
            # ("x:y,..."), and the plating's pixels on the sliver aft of the hull's last tiles.
            {"name": "sternEdge", "type": "string", "value": ",".join(
                f"{stern_x(y):.1f}:{y}" for y in range((FLOOR_ROW[3] + 1) * TILE, WATER_ROW * TILE + 9, 4))},
            {"name": "sternMarks", "type": "string", "value": json.dumps(shell_paint.marks(picture, extra == shell_paint.STERN))},
            {"name": "plateSeams", "type": "string", "value": json.dumps(shell_paint.seams(build_ship_map_module()))},
            {"name": "endCover", "type": "int", "value": END_COVER},
            {"name": "shellRooms", "type": "string", "value": json.dumps(shell_rooms())},
            {"name": "poolTile", "type": "int", "value": POOL_TILE},
            {"name": "poolSpans", "type": "string", "value": json.dumps([[(col(a) - 1) * TILE, (col(b) + 1) * TILE, deck] for deck, a, b in ALL_POOLS])},
            {"name": "shellDetails", "type": "string", "value": json.dumps(details)},
        ],
        "tilesets": [{
            "firstgid": 1, "name": "placeholder", "image": "../assets/tiles/placeholder.png",
            "imagewidth": TILESET_COLS * TILE, "imageheight": -(-count // TILESET_COLS) * TILE,
            "tilewidth": TILE, "tileheight": TILE,
            "tilecount": count, "columns": TILESET_COLS, "margin": 0, "spacing": 0,
        }],
        "layers": [
            tile_layer(1, "background", back),
            tile_layer(2, "solid", solid),
            tile_layer(3, "ladders", ladders),
            tile_layer(5, "exterior", exterior),
            {"id": 4, "name": "objects", "type": "objectgroup", "x": 0, "y": 0, "opacity": 1,
             "visible": True, "draworder": "topdown", "objects": objs},
        ],
    }


# --- Placeholder tileset ------------------------------------------------------------------------

def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


CLEAR = (0, 0, 0, 0)


def draw_tile(tile_id):
    """Returns a 16x16 grid of RGBA tuples for one placeholder tile."""
    px = [[CLEAR] * TILE for _ in range(TILE)]

    def rect(x0, y0, x1, y1, color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[y][x] = color

    if tile_id == STEEL:
        rect(0, 0, 15, 15, hex_rgba("#c9ced3"))
        rect(0, 0, 15, 0, hex_rgba("#e3e7ea"))
        rect(0, 15, 15, 15, hex_rgba("#a9b0b7"))
        px[3][3] = px[3][12] = px[12][3] = px[12][12] = hex_rgba("#a9b0b7")  # rivets
    elif tile_id in (FLOOR, LADDER_TOP):
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))     # steel slab
        rect(0, 0, 15, 3, hex_rgba("#b8434e"))      # carpet
        rect(0, 0, 15, 0, hex_rgba("#d4626c"))
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
        if tile_id == LADDER_TOP:
            rect(4, 0, 11, 15, hex_rgba("#3a3f47"))  # the hatch the ladder goes through
            rect(3, 0, 3, 15, hex_rgba("#e0e0e0"))
            rect(12, 0, 12, 15, hex_rgba("#e0e0e0"))
            rect(3, 0, 12, 0, hex_rgba("#f2c14e"))   # yellow safety edge
    elif tile_id == RAILING:
        # White rails and posts under a varnished wooden handrail, as on the promenade (§5.3).
        for x in (1, 9):
            rect(x, 3, x + 1, 15, hex_rgba("#ffffff"))
            rect(x + 1, 4, x + 1, 15, hex_rgba("#c7dcd0"))
        rect(0, 8, 15, 8, hex_rgba("#ffffff"))
        rect(0, 12, 15, 12, hex_rgba("#ffffff"))
        rect(0, 0, 15, 2, hex_rgba("#cd683d"))
        rect(0, 0, 15, 0, hex_rgba("#e6904e"))
        rect(0, 2, 15, 2, hex_rgba("#9e4539"))
    elif tile_id == GLASS_RAIL:
        # Decks 11 and 12: glass windbreak panels in white frames, a wooden handrail on top (§5.3).
        rect(0, 3, 15, 15, hex_rgba("#bfe6f5", 150))
        for x, y in ((4, 12), (5, 11), (6, 10), (10, 13), (11, 12)):
            px[y][x] = hex_rgba("#ffffff", 200)          # a glint on the glass
        rect(0, 3, 0, 15, hex_rgba("#ffffff"))
        rect(15, 3, 15, 15, hex_rgba("#e3e7ea"))
        rect(0, 0, 15, 2, hex_rgba("#cd683d"))
        rect(0, 0, 15, 0, hex_rgba("#e6904e"))
        rect(0, 2, 15, 2, hex_rgba("#9e4539"))
    elif tile_id == LOBBY_CARPET:
        # The lobbies' carpet: deep blue with a mosaic of lighter triangles (the user's photos).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#323353"))
        for x in (1, 6, 11):
            px[2][x] = px[2][x + 1] = px[2][x + 2] = hex_rgba("#4d9be6")
            px[1][x + 1] = hex_rgba("#4d9be6")
        for x in (4, 9, 14):
            px[0][x] = hex_rgba("#0b8a8f")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == WALNUT:
        # La Cucina's dark wood panelling (the user's photos): tall panels, a lighter edge.
        rect(0, 0, 15, 15, hex_rgba("#5e3d2c"))
        rect(0, 0, 0, 15, hex_rgba("#46291f"))
        rect(1, 0, 1, 15, hex_rgba("#74503a"))
        rect(8, 0, 8, 15, hex_rgba("#46291f"))
        rect(9, 0, 9, 15, hex_rgba("#74503a"))
    elif tile_id == CUCINA_WALL:
        # The grey-blue wall by La Cucina's entrance, a faint diamond lattice on it.
        rect(0, 0, 15, 15, hex_rgba("#66728c"))
        for i in range(16):
            px[i][i] = px[i][15 - i] = hex_rgba("#717d97")
    elif tile_id == DINING_WALL:
        # The dining rooms' cream walls.
        rect(0, 0, 15, 15, hex_rgba("#efe6d2"))
        rect(0, 0, 0, 15, hex_rgba("#e7dcc4"))
    elif tile_id in (DINING_CARPET, DIAMOND_CARPET, ATRIUM_CARPET):
        # Carpets on the steel deck: the dining rooms' dark floral, La Cucina's dark diamonds, the
        # atrium's blue-green.
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        base, dots = {DINING_CARPET: ("#45293f", ("#cd683d", "#fbb954", "#4d65b4")),
                      DIAMOND_CARPET: ("#2e222f", ("#9babb2",)),
                      ATRIUM_CARPET: ("#0b5e65", ("#8fd3ff", "#0eaf9b"))}[tile_id]
        rect(0, 0, 15, 3, hex_rgba(base))
        if tile_id == DIAMOND_CARPET:
            for x in (2, 10):
                px[1][x] = px[0][x + 1] = px[1][x + 2] = px[2][x + 1] = hex_rgba(dots[0])
        else:
            for i, (x, y) in enumerate(((1, 1), (5, 2), (8, 0), (12, 1), (14, 3), (3, 3))):
                px[y][x] = hex_rgba(dots[i % len(dots)])
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id in (BLISS_WALL, WINDJAMMER_WALL, GALLERY_WALL, THEATRE_WALL):
        # Bliss: near-black plum; the Windjammer: dark green; the gallery: white; the theatre: deep
        # navy (the user's photos), each with a faint seam.
        base, seam = {BLISS_WALL: ("#2b2433", "#342c3e"), WINDJAMMER_WALL: ("#1f3b35", "#25453e"),
                      GALLERY_WALL: ("#f2f2f0", "#e8e8e5"), THEATRE_WALL: ("#262440", "#2e2c4c")}[tile_id]
        rect(0, 0, 15, 15, hex_rgba(base))
        rect(0, 0, 0, 15, hex_rgba(seam))
    elif tile_id == BURL_WALL:
        # Burl wood, orange-brown and mottled (the Restaurant Reservations desk, the user's photo).
        rect(0, 0, 15, 15, hex_rgba("#b5653a"))
        for x, y in ((2, 3), (3, 3), (9, 1), (12, 6), (13, 6), (5, 9), (6, 10), (10, 12), (1, 13), (14, 14)):
            px[y][x] = hex_rgba("#9e4539")
        for x, y in ((7, 4), (11, 9), (3, 12), (14, 2)):
            px[y][x] = hex_rgba("#cd683d")
    elif tile_id == WOOD_FLOOR:
        # Warm wooden planks on the steel deck.
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#9e4539"))
        rect(0, 0, 15, 0, hex_rgba("#cd683d"))
        px[1][5] = px[2][5] = px[1][13] = px[2][13] = hex_rgba("#6e2727")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id in (BLISS_CARPET, LIBRARY_CARPET, THEATRE_CARPET, LOBBY6_CARPET):
        # Bliss: dark with grey and white dots; the library: cream with red diagonal strokes; the
        # theatre: deep red; deck 6's lobbies: purple-navy with gold.
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        base, marks = {BLISS_CARPET: ("#2e222f", ("#9babb2", "#ffffff")),
                       LIBRARY_CARPET: ("#e9e1d6", ("#9e4539", "#b33831")),
                       THEATRE_CARPET: ("#6e2727", ("#7a3045",)),
                       LOBBY6_CARPET: ("#323353", ("#f9c22b",))}[tile_id]
        rect(0, 0, 15, 3, hex_rgba(base))
        if tile_id == LIBRARY_CARPET:
            for x in (0, 4, 8, 12):
                px[0][x + 3] = px[1][x + 2] = px[2][x + 1] = px[3][x] = hex_rgba(marks[x // 4 % 2])
        else:
            for i, (x, y) in enumerate(((1, 1), (5, 2), (8, 0), (12, 1), (14, 3), (3, 3))):
                px[y][x] = hex_rgba(marks[i % len(marks)])
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id in (KIDS_WALL, TEEN_WALL, CASINO_WALL, ARCADE_WALL):
        # Splash Academy: sunny yellow; Entourage: deep teal; the casino: deep red; the arcade: night
        # blue; each with a faint seam.
        base, line = {KIDS_WALL: ("#fbe9a6", "#f4dd92"), TEEN_WALL: ("#0b4a50", "#0b5e65"),
                      CASINO_WALL: ("#5a1d2a", "#652333"), ARCADE_WALL: ("#1d1f3a", "#262a4a")}[tile_id]
        rect(0, 0, 15, 15, hex_rgba(base))
        rect(0, 0, 0, 15, hex_rgba(line))
    elif tile_id in (KIDS_CARPET, CASINO_CARPET, ARCADE_CARPET):
        # Splash Academy: bright blue with coloured dots; the casino: red and gold; the arcade and
        # Entourage: dark with neon specks.
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        base, marks = {KIDS_CARPET: ("#4d9be6", ("#f9c22b", "#e83b3b", "#1ebc73")),
                       CASINO_CARPET: ("#7a3045", ("#f9c22b", "#e83b3b")),
                       ARCADE_CARPET: ("#2e222f", ("#30e1b9", "#f04f78", "#a884f3"))}[tile_id]
        rect(0, 0, 15, 3, hex_rgba(base))
        for i, (x, y) in enumerate(((1, 1), (5, 2), (8, 0), (12, 1), (14, 3), (3, 3))):
            px[y][x] = hex_rgba(marks[i % len(marks)])
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == BALCONY_RAIL:
        pass    # solid but unseen: the game draws the balcony's front over it
    elif tile_id in (SPA_WALL, CAFE_WALL):
        # The spa: a soft sage; the Garden Café: pale grey-white panels (the user's photo).
        base, seam = {SPA_WALL: ("#dfe6d6", "#d2dbc7"), CAFE_WALL: ("#eef0ee", "#e0e4e2")}[tile_id]
        rect(0, 0, 15, 15, hex_rgba(base))
        rect(0, 0, 0, 15, hex_rgba(seam))
    elif tile_id == SAUNA_WALL:
        # The sauna and massage rooms: pale pine boards (a first, brighter orange stood out).
        rect(0, 0, 15, 15, hex_rgba("#ead2ae"))
        for y in (3, 7, 11, 15):
            rect(0, y, 15, y, hex_rgba("#dcbf96"))
        px[1][6] = px[9][13] = hex_rgba("#cfae82")
    elif tile_id == GYM_FLOOR:
        # The gym: sand-coloured rubber flooring, flecked (the user's photo; its picture lays the same over it: tools/build_gym.py).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#ba9a6c"))
        rect(0, 0, 15, 0, hex_rgba("#ceb080"))
        for x, y in ((1, 1), (5, 2), (9, 1), (13, 2)):
            px[y][x] = hex_rgba("#a88a60")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == CAFE_CARPET:
        # The Garden Café: a dark blue carpet with a small grey pattern (the user's photo).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#323353"))
        for x, y in ((2, 1), (6, 2), (10, 1), (14, 2)):
            px[y][x] = hex_rgba("#7f708a")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == SPINNAKER_CARPET:
        # The Spinnaker Lounge: a teal carpet hatched in cream (the user's photo; 2026-12-15).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#265c70"))
        for x, y in ((1, 1), (2, 1), (5, 2), (8, 1), (9, 1), (10, 2), (13, 1), (14, 2)):
            px[y][x] = hex_rgba("#cecbbe")
        for x in (4, 12):
            for y in range(4):
                px[y][x] = hex_rgba("#8fb0b4")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == SEVENSEAS_CARPET:
        # The Seven Seas: a navy carpet with cream waves (the photos of the real room; the user's 5K, 2026-12-15).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#222a4e"))
        for x, y in ((0, 2), (1, 1), (2, 1), (3, 2), (4, 2), (8, 1), (9, 2), (10, 2), (11, 1)):
            px[y][x] = hex_rgba("#cec4a4")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == SUSHI_WALL:
        # The Sushi Bar: the slate of its panels (its room is one picture over it: tools/build_sushi.py).
        rect(0, 0, 15, 15, hex_rgba("#4e5058"))
    elif tile_id == SUSHI_CARPET:
        # The Sushi Bar: a near-black carpet with rust-red twigs (the photos of the real room; the user's 12BE, 12BH, 2026-12-18).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#2c2228"))
        rect(0, 0, 15, 0, hex_rgba("#3a2e34"))
        for x, y, c in ((2, 2, "#a05434"), (3, 1, "#a05434"), (4, 1, "#80422e"), (9, 2, "#80422e"), (10, 1, "#a05434"), (13, 3, "#80422e")):
            px[y][x] = hex_rgba(c)
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == TEPPAN_WALL:
        # Teppanyaki: the slate of its panels (its room is one picture over it: tools/build_teppanyaki.py).
        rect(0, 0, 15, 15, hex_rgba("#4e5260"))
    elif tile_id == TEPPAN_FLOOR:
        # Teppanyaki: small pale stone tiles (the photos of the real room; the user's 12BO, 2026-12-18).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#c4baa8"))
        rect(0, 0, 15, 0, hex_rgba("#ded6c6"))
        for x in (0, 8):
            rect(x, 1, x, 3, hex_rgba("#a89e8e"))
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == BISTRO_WALL:
        # Le Bistro: warm golden damask.
        rect(0, 0, 15, 15, hex_rgba("#d9b77a"))
        for x, y in ((3, 3), (4, 2), (5, 3), (4, 4), (11, 11), (12, 10), (13, 11), (12, 12)):
            px[y][x] = hex_rgba("#c79f5e")
    elif tile_id == CANTINA_WALL:
        # Los Lobos: sunny terracotta plaster, a little uneven.
        rect(0, 0, 15, 15, hex_rgba("#e6904e"))
        for x, y in ((2, 4), (9, 2), (13, 9), (5, 12), (11, 14)):
            px[y][x] = hex_rgba("#d97f42")
    elif tile_id == CANTINA_FLOOR:
        # Los Lobos: a herringbone of brown boards, its blocks' ends (the photos of the real room; the user's 12AK, 2026-12-18).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 7, 3, hex_rgba("#70422e")), rect(8, 0, 15, 3, hex_rgba("#8c583c"))
        rect(0, 0, 15, 0, hex_rgba("#3a2824"))
        for x in (0, 8):
            rect(x, 0, x, 3, hex_rgba("#3a2824"))
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == BISTRO_CARPET:
        # Le Bistro: black with diamonds of dark teal and putty, seen at their front edge (as Los Lobos' floor).
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#22222a"))
        for x0, c in ((0, "#968e7e"), (8, "#103e4c")):
            for y in range(4):
                rect(x0 + 3 - y + 1, y, x0 + 3 + y + 1, y, hex_rgba(c))
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == BRIDGE_WALL:
        # The bridge: pale grey-blue steel panels, a seam on each.
        rect(0, 0, 15, 15, hex_rgba("#d3dde0"))
        rect(0, 0, 0, 15, hex_rgba("#bfcbd0"))
    elif tile_id == BRIDGE_FLOOR:
        # The bridge's floor: dark grey non-slip vinyl, flecked.
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#3e3546"))
        for x, y in ((2, 1), (7, 2), (11, 1), (14, 2)):
            px[y][x] = hex_rgba("#625565")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == MAHOGANY:
        # The lobbies' panelling: a warm terracotta wood with a faint lighter grain, as in the user's
        # deck 8 photo (2026-11-06: lighter than the dark maroon first drawn).
        rect(0, 0, 15, 15, hex_rgba("#b5604a"))
        for x, y in ((3, 2), (3, 3), (3, 4), (9, 8), (9, 9), (12, 12), (12, 13), (6, 14)):
            px[y][x] = hex_rgba("#c4735a")
        for x, y in ((7, 4), (13, 6), (1, 10)):
            px[y][x] = hex_rgba("#a5543f")
        rect(0, 0, 0, 15, hex_rgba("#9e4539"))
    elif tile_id in (HULL, EXT, EXT_FIXED):
        # The ship's off-white outer plating, clean (seams on every tile read as stripes).
        rect(0, 0, 15, 15, hex_rgba(PLATING))
    elif tile_id in (EXT_SLAB, EXT_FIXED_SLAB):
        # The plating along a deck's floor, plain like the rest.
        rect(0, 0, 15, 15, hex_rgba(PLATING))
    elif tile_id in (EXT_EDGE_L, EXT_EDGE_R):
        # The wall at the edge of the cut-away stretch, shaded toward the cut to show its thickness.
        rect(0, 0, 15, 15, hex_rgba(PLATING))
        for i, colour in enumerate(("#bfc5ca", "#c9ced3", "#d8dcdf")):
            x = i if tile_id == EXT_EDGE_L else 15 - i
            rect(x, 0, x, 15, hex_rgba(colour))
    elif tile_id in (EXT_CORNER_L, EXT_CORNER_R):
        # A rounded outer corner: plating inside a quarter circle.
        for y in range(16):
            for x in range(16):
                dx = 15 - x if tile_id == EXT_CORNER_L else x
                if dx * dx + (15 - y) * (15 - y) <= 16 * 16:
                    px[y][x] = hex_rgba(PLATING)
    elif tile_id == CREW_FLOOR:
        # Deck 3's crew corridor: grey-blue vinyl on the slab, speckled, no carpet.
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#7c93a0"))
        rect(0, 0, 15, 0, hex_rgba("#9db2bd"))
        px[1][3] = px[2][9] = px[1][13] = hex_rgba("#c7dcd0")
        px[2][5] = px[3][11] = px[3][1] = hex_rgba("#625565")
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == SLAB:
        # The deck's steel slab with nothing laid on it: under the ship's structure.
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id in (FRAMES, FRAMES_RIB):
        # The ship's structure between a corridor's end and the plating: plain grey steel, and on
        # every second column a frame rib with its lit edge.
        rect(0, 0, 15, 15, hex_rgba("#9babb2"))
        if tile_id == FRAMES_RIB:
            rect(6, 0, 7, 15, hex_rgba("#7f708a"))
            rect(8, 0, 8, 15, hex_rgba("#b2ba90"))
    elif tile_id in (END_WALL_L, END_WALL_R):
        # A corridor's end wall, turning away from us: the cream wall in three darkening steps
        # toward the structure behind it.
        steps = ("#cdbfa6", "#d9cdb6", "#e2d7c2")
        for i, colour in enumerate(steps):
            x0, x1 = i * 5, i * 5 + 4 if i < 2 else 15
            if tile_id == END_WALL_R:
                x0, x1 = 15 - x1, 15 - x0
            rect(x0, 0, x1, 15, hex_rgba(colour))
    elif tile_id == CABIN_WALL:
        # The cabin corridors' wallpaper: the cream wall with a faint diamond lattice, a shade off it.
        rect(0, 0, 15, 15, hex_rgba("#e9dfcc"))
        for i in range(8):
            for x, y in ((i, 7 - i), (8 + i, i), (i, 8 + i), (8 + i, 15 - i)):
                px[y][x] = hex_rgba("#e4d9c4")
    elif tile_id == POOL_TILE:
        # A pool's tiled side and bottom: pale blue tiles with white grout.
        rect(0, 0, 15, 15, hex_rgba("#8fd3ff"))
        for g in (0, 8):
            rect(0, g, 15, g, hex_rgba("#e3f4fb"))
            rect(g, 0, g, 15, hex_rgba("#e3f4fb"))
    elif tile_id == CABIN_CARPET:
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))      # steel slab
        rect(0, 0, 15, 3, hex_rgba("#484a77"))       # blue-grey carpet
        for x, y in ((1, 1), (2, 0), (3, 0), (4, 1), (5, 2), (6, 2), (7, 1),
                     (9, 1), (10, 0), (11, 0), (12, 1), (13, 2), (14, 2), (15, 1)):
            px[y][x] = hex_rgba("#c7dcd0")           # its thin white wave
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id == DECK_PAINT:
        rect(0, 0, 15, 15, hex_rgba("#c7cdd2"))      # white-painted steel slab
        rect(0, 0, 15, 3, hex_rgba("#ab947a"))       # tan non-skid deck paint
        rect(0, 0, 15, 0, hex_rgba("#c2ad92"))
        px[2][4] = px[1][11] = px[3][14] = hex_rgba("#9a8469")  # the non-skid grit
        rect(0, 15, 15, 15, hex_rgba("#a9b0b7"))
    elif tile_id == LADDER:
        rect(3, 0, 3, 15, hex_rgba("#d8dde2"))
        rect(12, 0, 12, 15, hex_rgba("#d8dde2"))
        for y in (2, 7, 12):
            rect(4, y, 11, y, hex_rgba("#b8bec5"))
    elif tile_id == BACKWALL:
        rect(0, 0, 15, 15, hex_rgba("#e9dfcc"))
    elif tile_id == WAINSCOT:
        rect(0, 0, 15, 15, hex_rgba("#e9dfcc"))
        rect(0, 6, 15, 15, hex_rgba("#dccfb8"))      # muted wainscot along the floor
        rect(0, 6, 15, 6, hex_rgba("#cfc1a8"))
    elif tile_id == TEAK:
        rect(0, 0, 15, 15, hex_rgba("#8e98a3"))
        rect(0, 0, 15, 3, hex_rgba("#b07a45"))
        rect(0, 0, 15, 0, hex_rgba("#c8925c"))
        rect(7, 0, 7, 3, hex_rgba("#7d5530"))
        rect(0, 15, 15, 15, hex_rgba("#6f7882"))
    elif tile_id in (VENUEWALL, CREWWALL, ATRIUMWALL, DIMWALL):
        rect(0, 0, 15, 15, hex_rgba({VENUEWALL: "#dfe6e8", CREWWALL: "#e8dccd",
                                     ATRIUMWALL: "#f1e8cf", DIMWALL: "#b9b4aa"}[tile_id]))
    elif tile_id == NAVY:
        rect(0, 0, 15, 15, hex_rgba("#1d2b53"))
        rect(0, 0, 15, 0, hex_rgba("#2b3d6e"))
    return px


def write_png(path, width, height, pixels):
    raw = b"".join(b"\x00" + b"".join(bytes(p) for p in row) for row in pixels)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


# --- The ship's sun livery -------------------------------------------------------------------------

# The bow's smooth white plating, drawn over the tiles' steps along the raked stem, runs back to here.
LIVERY_END = BOW["block"] + 1.8


def livery_box():
    """The bow's hull block, in pixels: from the stem's tip back to the block's end, from under the
    forecastle down to the waterline."""
    x0, x1 = col(BOW["stem"][7]) * TILE, col(LIVERY_END) * TILE
    y0, y1 = (FLOOR_ROW[7] + 1) * TILE, (WATER_ROW + 1) * TILE
    return x0, y0, x1, y1


def livery_by_hand(edited, built):
    """The user's Paint copy of the livery (white is empty: the livery has no white), as the game
    takes it: Paint's blended edges are brought to the nearest of the livery's flat colours or to
    empty. A colour the user took out (under 100 px of it left) is not one of them."""
    from PIL import Image
    import numpy as np
    assert edited.size == built.size, f"livery-by-hand.png is {edited.size}, not {built.size}"
    rgb = np.asarray(edited.convert("RGB"))
    shades, at, count = np.unique(rgb.reshape(-1, 3), axis=0, return_inverse=True, return_counts=True)
    flat = {c[:3] for _, c in built.getcolors(1 << 24) if c[3]}
    flat = [c for c in map(tuple, shades[count >= 100].tolist()) if c in flat]
    to = np.array([(255, 255, 255, 0)] + [c + (255,) for c in flat], np.uint8)
    far = ((shades[:, None].astype(int) - to[None, :, :3].astype(int)) ** 2).sum(-1)
    return Image.fromarray(to[far.argmin(1)][at.reshape(-1)].reshape(rgb.shape[:2] + (4,)))


def livery_pieces(ext, solid):
    """The ship's sun livery (§5.3), the real one after the user's side photo (`tools/build_livery.py`
    builds it from PixelLab tiles), cut by the wall each part of it is painted on: each deck's piece
    of the side fades with that deck's cut-away, a room's with its room's, the fixed ends never.
    Nothing forward of the stem's smooth edge, nothing where there is no shell (the promenade's
    opening). Writes the pieces into an atlas (assets/ship/livery.png and .json) and returns them
    as "frame:x:y:owner" for the map."""
    from PIL import Image
    from build_livery import ORIGIN

    # (The user's own touches come first: `livery-by-hand.png`, a copy of `livery.png` edited by
    # hand, is used in its place while it is there; `tools/build_livery.py` never writes it.)
    by_hand = ROOT / "assets" / "source" / "livery" / "livery-by-hand.png"
    src = Image.open(ROOT / "assets" / "source" / "livery" / "livery.png").convert("RGBA")
    if by_hand.exists():
        src = livery_by_hand(Image.open(by_hand), src)
        print("the livery: from livery-by-hand.png (the user's own)")
    W, H = src.size
    ox, oy = ORIGIN
    import numpy as np
    import shell_paint
    # (The hull's soft patches run on over the paint, as over the plating round it, 2026-12-17.
    # Their own file stays flat.)
    rgba = np.array(src)
    rgba[..., :3] = shell_paint.weathered(rgba[..., :3].astype(np.float32), ox, oy)
    plain_to = col(LIVERY_END) * TILE

    def tile_owner(r, c):
        t = ext[r][c] if 0 <= r < ROWS and 0 <= c < COLS else 0
        if t in EXT_CUT:
            deck = next((d for d in DECKS if FLOOR_ROW[d] - DECK_ROWS < r <= FLOOR_ROW[d]), None)
            return str(shell_owner(deck, c)) if deck is not None else "fixed"
        # The hull below deck 3, and the walls at the decks' ends, never cut away.
        if t or FLOOR_ROW[3] < r <= WATER_ROW or (0 <= r < ROWS and 0 <= c < COLS and solid[r][c]):
            return "fixed"
        return "fixed" if c * TILE < plain_to else None  # the bow's smooth plating, over the tiles' steps

    r0, c0 = oy // TILE, ox // TILE
    rows, cols = (oy + H - 1) // TILE - r0 + 1, (ox + W - 1) // TILE - c0 + 1
    names = sorted({o for r in range(rows) for c in range(cols) if (o := tile_owner(r0 + r, c0 + c))})
    ids = np.zeros((rows, cols), np.int16)
    for r in range(rows):
        for c in range(cols):
            o = tile_owner(r0 + r, c0 + c)
            ids[r, c] = names.index(o) + 1 if o else 0
    ys, xs = np.mgrid[0:H, 0:W]
    own = ids[(ys + oy) // TILE - r0, (xs + ox) // TILE - c0]
    stem = np.array([stem_x((y + oy) / TILE) for y in range(H)])
    own[xs + ox < stem[:, None] + 2] = 0                   # nothing forward of the stem's smooth edge
    own[rgba[..., 3] == 0] = 0
    for deck, m in BALCONY_FROM.items():                   # none over the balconies: they are open
        band = (ys + oy > floor_y(deck) - DECK_PITCH) & (ys + oy <= floor_y(deck))
        own[band & (xs + ox >= exact_x(m) - 4)] = 0
    # Each owner's paint, in chunks of at most CHUNK wide, trimmed.
    CHUNK = 1024
    pieces = []
    for i, o in enumerate(names, 1):
        layer = rgba.copy()
        layer[own != i] = 0
        for cx in range(0, W, CHUNK):
            part = Image.fromarray(layer[:, cx:cx + CHUNK])
            box = part.getbbox()
            if box:
                pieces.append((o, cx + box[0], box[1], part.crop(box)))
    # Shelf-pack them into one atlas.
    AW = 4096
    pieces.sort(key=lambda p: -p[3].height)
    x = y = shelf = 0
    places = []
    for o, px, py, im in pieces:
        if x + im.width > AW:
            x, y, shelf = 0, y + shelf + 1, 0
        places.append((o, px, py, im, x, y))
        x += im.width + 1
        shelf = max(shelf, im.height)
    atlas = Image.new("RGBA", (AW, y + shelf))
    frames, out = {}, []
    for i, (o, px, py, im, ax, ay) in enumerate(places):
        atlas.paste(im, (ax, ay))
        name = f"p{i}"
        frames[name] = {"frame": {"x": ax, "y": ay, "w": im.width, "h": im.height}, "rotated": False,
                        "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": im.width, "h": im.height},
                        "sourceSize": {"w": im.width, "h": im.height}}
        out.append(f"{name}:{ox + px}:{oy + py}:{o}")
    atlas.save(ROOT / "assets" / "ship" / "livery.png", optimize=True)
    (ROOT / "assets" / "ship" / "livery.json").write_text(json.dumps(
        {"frames": frames, "meta": {"image": "livery.png", "size": {"w": AW, "h": atlas.height}, "scale": "1"}}),
        encoding="utf-8")
    return out


def build_tileset():
    """The tileset: the placeholder tiles, then the side's painted ones (after build_map()), in rows
    of TILESET_COLS."""
    from PIL import Image
    import numpy as np
    import shell_paint

    colours = np.array([shell_paint.rgba(i) for i in range(len(shell_paint.PALETTE))], np.uint8)
    tiles = [np.array(draw_tile(i), np.uint8) for i in range(1, TILE_COUNT + 1)] + [colours[block] for block in SHELL_TILES]
    sheet = np.zeros((-(-len(tiles) // TILESET_COLS) * TILE, TILESET_COLS * TILE, 4), np.uint8)
    for k, t in enumerate(tiles):
        y, x = k // TILESET_COLS * TILE, k % TILESET_COLS * TILE
        sheet[y:y + TILE, x:x + TILE] = t
    assert sheet.shape[0] <= 8192, ("the tileset past a texture's size", sheet.shape)
    out = ROOT / "assets" / "tiles" / "placeholder.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet).save(out, optimize=True)
    return out


def build_ship_map_module():
    """This module as the painter needs it: the one imported, not `__main__`."""
    import build_ship_map
    return build_ship_map


def main():
    map_path = ROOT / "maps" / "ship.json"
    map_path.parent.mkdir(parents=True, exist_ok=True)
    map_path.write_text(json.dumps(build_map(), separators=(",", ":")), encoding="utf-8")
    # The plan's world (tools/population.py), with this run's positions.
    from build_world import build_world
    world_path = ROOT / "maps" / "world.json"
    world_path.write_text(json.dumps(build_world(), separators=(",", ":")), encoding="utf-8")
    print("wrote", map_path.relative_to(ROOT))
    print("wrote", world_path.relative_to(ROOT))
    print("wrote", build_tileset().relative_to(ROOT))


if __name__ == "__main__":
    # Through the module as imported, so tools/build_world.py sees this run's state (the balconies).
    import build_ship_map
    build_ship_map.main()
