"""How far each background prop is washed toward the corridor wall, place by place (the user, 2026-11-20,
an audit of the background props deck by deck, each place shown in the game at 35%, 20% and 12%).

Every prop of the background has three twins in the ship's atlas (`tools/build_ship_art.py`): `-bg` (35%,
the old level), `-w20` (20%) and `-lt` (12%, the gym's and the theatre's). The map and the world are written
with `-bg`, and `frame()` turns each into the twin of its place: `tools/build_ship_map.py`'s `put()` and
`tools/build_world.py`'s last pass over its things.

**The guest cabin corridors stay at 35%**, as they were ("Those guest cabin corridors remain as they were
before this entire update"): their pictures, extinguishers, exit signs and carts are laid by the game itself
(the ship scene's corridor decoration, `-bg`), never through here. Doors she cannot use and railings keep
35% too (not part of the audit), and the rooms she enters keep their own wash.
"""

# A deck's level, where no place below says otherwise.
DECKS = {3: 20, 4: 20, 5: 20, 6: 20, 7: 20, 8: 35, 9: 35, 10: 20, 11: 20, 12: 20}
# Places with their own level: (deck, from m, to m, level), as tools/ship_layout.py's VENUES has them.
PLACES = [
    (6, 64, 74, 12),        # the Internet Cafe's desks, chairs and people; its wall's picture at 20% (the user, 2026-12-18, of 20%, 12% and 8%)
    (6, 160, 194, 12),      # the Library
    (7, 130, 150, 12),      # the Art Gallery's easels, statues and benches; its wall's picture at 20% (2026-12-18, as the Internet Cafe's)
    (7, 172, 186, 12),      # Tradewinds' things and its shopper; its wall's picture at 20% (2026-12-18, as the Internet Cafe's)
    (7, 110, 130, 8),       # Magnum's, the dark wood bar, at 8% (the user, 2026-12-05: 12% before, then its own colours, then
                            # with the new pianist "Let's make the props 8%")
    (11, 55, 65, 12),       # the spa's salon, made again (the user, 2026-12-15: "Let's make all 12%")
    (11, 202, 210, 12),     # the Sports Bar, dark cherry wood (its room one picture since 2026-12-15)
    (6, 110, 124, 0),       # Bliss, the dark lounge with the DJ: its props in their own colours (the user, 2026-11-26, of 20%, 12%
                            # and their own colours shown in place: "3")
    (5, 202, 255, 12),      # the Seven Seas, as its room's picture and its diners (the user, 2026-12-15: "all the props in the Seven Seas")
    (5, 150, 168, 0),       # La Cucina in its own colours (the user, 2026-11-26)
    (12, 44, 57.5, 12),     # the Spinnaker Lounge, as its room's picture (the user, 2026-12-15, of its own colours, 12% and 20%)
    # Cagney's at 8%, as its room's picture, its door too (the user, 2026-12-18, of its own colours, 8%, 12% and 20%; in its own since 2026-11-26).
    (12, 164, 174, 8),
    (12, 174, 182, 12),     # the Sushi Bar, as its room's picture (the user, 2026-12-18: 12BL, of 8%, "the colors are too strong", 12% and 20%)
    (12, 182, 194, 12),     # Teppanyaki, as its room's picture and the Sushi Bar next door (2026-12-18)
]
# The balconies outside decks 8 to 10 (the outside route).
BALCONIES = 20
# Pieces with a level of their own wherever they stand: the casino's slot machines, washed less than the casino
# round them (the user, 2026-11-23, with the highlight of what she can use: "too washed out").
PIECES = {"slot-pair": 12}
SUFFIX = {35: "-bg", 20: "-w20", 12: "-lt", 8: "-w8", 0: ""}
KEEP = ("door", "railing")


def level(deck, m=None, balcony=False):
    if balcony:
        return BALCONIES
    for d, a, b, lv in PLACES:
        if d == deck and m is not None and a <= m < b:
            return lv
    return DECKS.get(deck, 35)


def frame(name, deck, m=None, balcony=False):
    """The twin of a `-bg` piece for its place; anything else as it is."""
    if not isinstance(name, str) or not name.endswith("-bg") or name.startswith(KEEP):
        return name
    base = name[:-3]
    return base + SUFFIX[PIECES.get(base) or level(deck, m, balcony)]


def table(to_x):
    """The levels for the game (the map's `washLevels`; src/highlight.js): what a thing she can use in full colour
    pulses down to, as the props round it are washed. `to_x`: metres to px."""
    return {"decks": DECKS, "places": [[d, to_x(a), to_x(b), lv] for d, a, b, lv in PLACES], "balconies": BALCONIES,
            "default": 35}
