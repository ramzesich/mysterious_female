"""Packs the plan's own things (the delivery robot, the gulls, ... : PixelLab map objects, one
generation each, kept raw in assets/source/things/<name>.png) into an atlas, assets/sprites/things.png
+ things.json, each converted to Resurrect 64 and trimmed to what is drawn.

    python tools/build_things.py [--preview out.png]

`SCALE` shrinks a piece that came out too big next to her (box resampling, then the palette again),
as tools/build_ship_art.py's `height` does: name -> its height in the game, px.
"""

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

from palettize import palettize

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "things"
OUT = ROOT / "assets" / "sprites"

# Heights in the game, px (she is 59): a herring gull stands about knee-high.
SCALE = {"gull-perched": 20, "gull-up": 22, "gull-down": 10, "robot": 52,
         # The bow's flocks' other poses (the hull's top review's 10, the user, 2026-11-27: edits of the perched gull,
         # `tries/gull-poses/`), each at the perched one's scale: preening, sitting, looking back, dozing.
         "gull-preen": 19, "gull-sit": 13, "gull-look": 20, "gull-doze": 17,
         # Two sunbathers, each on a lounger of their own (the pool deck, by the first pool).
         "sunbather-1": 33, "sunbather-2": 20,
         # Region 7's balconies with someone on them: a man asleep on a lounger, a couple at breakfast.
         "balc-sunbather": 32, "balc-breakfast": 46,
         "sunbather-4": 22,
         # Region 9: the wedding cake, carried at her hands: its top about level with her head.
         # (Made again after the balance bar's own, the user's 12O, 2026-12-17: `wedding-cake/`.)
         "wedding-cake": 30,
         # The things to find, region 1 (docs/plan-three-uses.md §4.1): Bumbot's tennis ball, wool and
         # feather on a stick, her little flag of Ukraine on its stand.
         # (His ball is his rattle ball since 2026-12-02, from the user's photo (bumbot_1), 10 px by
         # majority in its own colours, the user's A of four; the name stays `tennis-ball`. It was a
         # tennis ball 8 px and its outline, `SEAM`, the user's choice of six, 2026-11-17.)
         # (Since 2026-11-19 each made from its close-up, `FROM_CLOSEUP`, a little bigger than life: the
         # user, "A and C". The wool: a small picture of its own, its strand over the basket's rim.)
         "tennis-ball": 10, "wool": 10,
         # (Her flag of Ukraine since 2026-12-02 the user's own Paint edit, 10 x 16, its shield set by hand: `BY_HAND`.)
         # §4 2.1's things to find, each its close-up shrunk (the user approved each in place): Bumbot's
         # snack tube, massage gun and remote-controlled car; her massage pad (her diary until 2026-11-28); her plant, an Albuca bracteata since
         # 2026-11-28 (the user's), its pot as wide as the sapling's was. (Her bookmark in its book was kept finished,
         # mended by hand: its cat head; since 2026-12-02 her Casio clock in its place, the user's Paint edit, `BY_HAND`.)
         # (His snack is his cat sticks since 2026-12-02, the name staying `snack-tube`: the user's own Paint edit, `BY_HAND`.)
         "massage-gun": 16, "rc-car": 18, "massage-pad": 6, "plant-pot": 15,
         # Her other pickups (2026-11-20, part of 2.1): the grip socks, the stage manager's pills.
         "grip-socks": 10, "pills-bottle": 12,
         # Bumbot's owl toy (5; his collar bell until 2026-12-02, `owl-toy` by name), lying on the promenade's
         # deck once the gull has dropped it: its close-up shrunk by majority, 14 px tall (the user's size of three). (The
         # gull holding it, `gull-owl-*`, is the game's own gull frames with the owl at 10 px hanging from the beak:
         # `gull-owl/owl.py`, its README.)
         "owl-toy": 14,
         # The promenade's wall lights (deck 6, ten along it; the owl's gull on one): a round caged
         # bulkhead light and an oval one, a little bigger than life (the user chose 3 and 4, size B,
         # 2026-11-20; `lamps/README.md`).
         "lamp-round": 23, "lamp-oval": 17,
         # The breakfast round's tray, carried in both hands (the tray a hand's width).
         "breakfast-tray": 12,
         # Steps 1 to 4's pictures drawn in code, generated instead (the art rule looked back over,
         # the user, 2026-11-17; raw ids and the tries in `assets/source/things/tries/README.md`):
         # the four other desk flags, as tall as hers; the climb's shelf and its laundry cart (the
         # linen room's had stood in for it); the knitting lady's basket; the hand a cabin door puts
         # out; the heart her cry shows. (`icon-mute`, the quiet place's sign, is kept at its size.)
         "flag-se": 13, "flag-fi": 13, "flag-ee": 13, "flag-dk": 13,
         "wall-shelf": 5, "knit-basket": 9, "door-hand": 4, "icon-heart": 14,
         # (The vase's hand-over: the same hand open and gripping, edits of it, shrunk by majority to 6: the user's NH,
         # 2026-12-11, `tries/README.md`; by box they were blobs.)
         "door-hand-open": 6, "door-hand-grip": 6,
         # (The laundry cart is kept at its size: its rows cut, not shrunk, and its rim mended. The
         # feather toy was its close-up shrunk from 2026-11-19, the purple-handled one before it
         # `tries/feather-toy-purple.png`; since 2026-12-02 his own, laid on its shelf by
         # `tools/build_feather_toy.py`.)
         }

# The things to find drawn in the world from their close-ups (assets/source/closeups/, the user's "A and
# C", 2026-11-19): the world's sprite is the close-up shrunk, so the two are one picture.
CLOSEUPS = SRC.parent / "closeups"
FROM_CLOSEUP = {"tennis-ball": "ball",
                "massage-gun": "massage", "rc-car": "car", "massage-pad": "pad", "grip-socks": "socks",
                "pills-bottle": "pills", "owl-toy": "owl", "plant-pot": "plant"}
# A slight outline round a picture, in one of its own darker colours (the user, 2026-11-20: the socks
# and the pills, "give them a slight outline"): name -> its colour.
OUTLINE = {"grip-socks": "cf657f", "pills-bottle": "cd683d"}
# Pixels set by hand at the end (x, y in the finished sprite -> colour): the pills' label, a dark title
# and two lines of print, as on its close-up; its top row the cap's white ridges, as on the close-up, and
# its foot made even, a band of yellow and rounded corners (the user, 2026-11-20).
# Her massage pad's rosettes in a regular rhythm (the user, 2026-11-28, A, the lower rows a px up): row 0 the crowns
# along its top on every other px, row 1 the middle row on the odd px, rows 2 and 3 the bottom row's two lines on the
# even px, row 4 plain fabric; its ends and its bottom row as shrunk.
PAD_ROWS = {0: ("0b2879", range(2, 15, 2)), 1: ("051e64", range(3, 14, 2)), 2: ("031b60", range(2, 13, 2)),
            3: ("031b60", range(4, 11, 2)), 4: ("031859", ())}
PAD_MEND = {(x, y): ("faf4e3" if x in whites else fabric) for y, (fabric, whites) in PAD_ROWS.items() for x in range(1, 16)}
# Bumbot's massage gun: a bump under its nozzle as over it, a massage head's (the user, 2026-11-28).
MEND = {"massage-pad": PAD_MEND,
        "massage-gun": {(1, 4): "00020c", (2, 4): "090e17"},
        "pills-bottle": {(1, 7): "3e3546", (2, 7): "3e3546", (3, 7): "3e3546", (4, 7): "3e3546", (1, 9): "9babb2", (2, 9): "9babb2", (3, 9): "9babb2", (4, 9): "9babb2", (1, 11): "9babb2", (2, 11): "9babb2", (3, 11): "9babb2", (1, 0): "c7dcd0", (2, 0): "ffffff", (3, 0): "c7dcd0", (4, 0): "ffffff", (5, 0): "c7dcd0", (0, 12): "cd683d", (1, 12): "f9c22b", (1, 13): "cd683d"}}

# Generated, paid for, and not used: the folded newspaper came drawn tilted, a smudge at the 3 px
# of a paper on the carpet; the paper round's papers are drawn in code (the user, 2026-11-16).
SKIP = {"newspaper",
        # (The rolling cup's frames as the user touched them, one row read by tools/build_cup.py, not a sprite.)
        "drink-cup-by-hand",
        # (Butterflies made to circle over her head in code: the user would have them drawn with her,
        # and they are, in her dazed clips.)
        "butterfly-open", "butterfly-closed",
        # (A first armchair for the knitting lady, drawn turned three-quarters while she is in flat
        # profile: the user had it drawn again round her own seated pose, `knit-chair`.)
        "knit-chair-turned"}

# Colours changed after the palette: PixelLab drew the parasol's stripes maroon and pink; in the
# game they are the life rings' red and white. name -> {from: to}.
RECOLOUR = {
    # (The breakfast's lady, 10BK, 2026-12-14: her pink robe came out of the palette in patches of lilac and salmon; two near pinks.)
    "balc-breakfast": {"eaaded": "f3b6cd", "ed8099": "e69ab9", "a24b6f": "b56a8e"},
    "parasol-open": {"7a3045": "e83b3b", "9e4539": "e83b3b", "6e2727": "ae2334", "966c6c": "c7dcd0",
                     "9babb2": "ffffff"},
    "parasol-closed": {"c32454": "e83b3b", "7a3045": "ae2334", "831c5d": "ae2334", "966c6c": "c7dcd0",
                       "fdcbb0": "ffffff", "9babb2": "ffffff"},
    # Sweden's blue and yellow came out a dull violet and an olive on the palette.
    "flag-se": {"484a77": "4d65b4", "8fd3ff": "4d65b4", "d5e04b": "f9c22b", "a2a947": "f9c22b"},
    # (The old car's two rubbery wheels went to the palette's brightest cyans here until 2026-12-02.)
}
# Rows taken out of a piece (its own rows, top to bottom, after trimming) rather than shrinking it,
# which would blur its stripes: the old lady's parasol came as long as she is tall, open and furled.
CUT_ROWS = {"parasol-open": [(30, 44)], "parasol-closed": [(16, 28), (45, 50)],
            # (The delivery robot seen from the side, the user's try 4 of four, 2026-11-25, turned to face the way it
            # drives: 56 px, four rows of its plain body out to its old 52; `tries/robot-side/`.)
            "robot": [(36, 40)]}
# A piece leaning (nothing stands by itself on a crook handle): its rows pushed sideways, one px
# for every so many rows up from its foot, to the left. The furled parasol leans on the sunbed.
LEAN = {"parasol-closed": 3}
# A part of a piece cut off (its own px after trimming: left, top, right, bottom).
CROP = {}
# Shrunk by the colour that covers most of each new pixel, not by averaging: a little flag's cloth
# averaged with its dark outline came out dull (the Ukrainian flag had too, in the game since
# step 4): the four other desk flags and hers (the art rule looked back over, 2026-11-17).
BY_MAJORITY = {"flag-se", "flag-fi", "flag-ee", "flag-dk", "wool",
               "massage-gun", "plant-pot", "rc-car", "massage-pad", "tennis-ball", "grip-socks", "pills-bottle", "owl-toy", "lamp-round", "lamp-oval",
               "door-hand-open", "door-hand-grip"}
# Shrunk keeping a thin white line that reads it, then outlined: the tennis ball's seam (by majority
# it was lost, a plain yellow dot; the user: "has to look like a tennis ball", and chose an olive
# outline, 2026-11-17). name -> the outline's colour.
SEAM = {}   # (the tennis ball's was "a2a947", until it became his rattle ball, 2026-12-02)
# Kept in their own colours, not put on the palette: Bumbot's flamingo (7, `sardine-case`, on the sushi chef's hand and
# his case, its legs hanging: `assets/source/closeups/tries/flamingo/case.py`; until 2026-12-02 his tin of sardines,
# `sardine-tin`, drawn by hand at its size in its close-up's blue silver: shrunk, the close-up was a grey blob, and on the
# palette its greys went purple).
# His folded t-shirt (13), on deck 12's lounger: PixelLab's small folded shirt (`tries/tshirt/3.png`, the user's
# choice), its purples set to the close-up's navies by lightness, 20 x 12 (the user, 2026-11-21: "Better"); not the
# close-up shrunk (that read as a dark bag), and no logo (folded, it would not show: the user).
# The life-jacket box at the boat walkway's aft end (book 11 on its lid; the user chose try 2 of two, 2026-11-21): white,
# which the palette turns pale green; kept so, and washed as the walkway's background is (`WASH`).
# The boat drill's warning light (the user, 2026-11-21: "a proper red warning light"; try 2 of two, a red lens in a cage
# hanging from a ceiling mount, `tries/warning-light/`): its reds kept, and a twin with the lens off (`DIM`).
# The console table at the end of deck 9's officers' corridor (book 14 on it; the user chose try 4 of four, a half-moon
# one, 2026-11-21, `tries/console-table/`): its honey teak kept (palettized, browns go mauve), washed as deck 9 inside.
# The lifeboat's roof hatch, its back and its lip (the user, 2026-11-21; `tools/build_hatch.py`): cut from the boat's own
# washed picture, kept so.
# (Delivery 1's vase of flowers and the low table it waits on, §5 3.2: in their own colours, as the user approved them;
# `delivery/`, its README.)
OWN_COLOURS = {"massage-gun", "plant-pot", "massage-pad", "robot", "splash-pillow", "grip-socks", "canister", "delivery-vase", "delivery-teapot", "delivery-pillow-bottom", "delivery-pillow-mid", "delivery-pillow-top", "tray-stand", "tshirt-folded", "sleepmask", "guitar-pick", "lifejacket-box", "warning-light", "console-table",
               "lifeboat-hatch-back", "lifeboat-hatch-front"}
# (The gym's balls, every frame of their roll: tools/build_gym_ball.py.)
OWN_COLOURS |= {f"gym-ball-{c}-{i:02d}" for c in ("purple", "blue") for i in range(32)}
# (Part 11's third round, deck 5, 2026-11-29: generated at their size with the game's own props as their style, approved as drawn.)
OWN_COLOURS |= {"linen-dolly", "water-crates", "porter-bags"}     # (part 11's third round, 38, 40, 41)
# (The two pillows under the feather's shelf on deck 4, in the laundry cart's place: F8, the user's play, 2026-11-29;
# generated at their size with the delivery's pillows as the style, `tries/f8/`.)
OWN_COLOURS |= {"pillow-pair"}
OWN_COLOURS |= {"pillow-lot-1", "pillow-lot-2", "pillow-lot-3", "pillow-lot-2-flat", "pillow-lot-3-flat", "pillow-hand"}     # (deck 9's steward, his trolley's pillows, 2026-12-13: tries/linen-load/, tries/pillow-hand/)
# La Cucina's wheel of parmesan (36): sixteen pictures of a turn, tools/build_cheese_wheel.py, each on the disc's canvas.
WHEEL = {f"cheese-wheel-{i:02d}" for i in range(16)}
OWN_COLOURS |= WHEEL
OWN_COLOURS |= {"cabin-bag", "wine-crates", "toy-buggy"}
# (Deck 7's duty-free carton on its cart, part 11's row 31, the user's try E, 2026-12-06: `tries/duty-carton/`.)
OWN_COLOURS |= {"duty-carton"}
OWN_COLOURS |= {"flat-palm", "flat-sun", "picture-d4-ship"}     # (the theatre's scenery flats by deck 7's aft flight, generated, washed 20%: deck 7's play-test, 8, 2026-12-09)
OWN_COLOURS |= {"feather-toy", "rc-car", "tennis-ball", "owl-toy", "sardine-case", "gull-owl-perched", "gull-owl-up", "gull-owl-down"}     # (Bumbot's own, from his photos (his robot car 18 px high, the user's choice of three; his rattle ball, `tennis-ball` by name; his owl toy, `owl-toy` by name, and in the gull's beak: the gull's own pixels are on the palette already): white feathers go green on the palette, 2026-12-02)
OWN_COLOURS |= {"guitar-amp", "guitar-cable"}     # (deck 6's Windjammer, the guitarist's, 2026-12-01)
OWN_COLOURS |= {"garment-rail", "garment-rail-clothes", "skateboard", "pj-pillow", "power-board"}     # (deck 4's fill, 43 and 48, 2026-11-30)     # (`rc-car` is Bumbot's own toy car, a thing to find)
# Deck 6's fill (part 11's third round, step 5; the preview approved 2026-12-02), generated at their size and approved as
# drawn (assets/source/things/tries/deck6/, its README in assets/source/people/tries-deck6/): 28 the gift shop's basket of
# rolled towels, 29 the returned books, 22 the Library's step stool, 13 the crew's binoculars on the promenade's sill,
# 75 the deckhand's brass tap; 76 the reader's sheet (the folded newspaper of the first tries, skipped below until now: the
# preview's sheet, approved as it flew); 61 the rolling cup, every frame of a turn (tools/build_cup.py), on one canvas.
CUP = {f"drink-cup-{i:02d}" for i in range(32)}
OWN_COLOURS |= {"towel-basket", "returned-books", "library-stool", "binoculars-sill", "hose-tap", "reader-sheet"} | CUP
# (The gift shop's dress rack cut in two, frame and dresses, from the map's piece washed 20% as it stood: the user's D8,
# 2026-12-02, assets/source/things/tries/deck6/shop_rack_cut.py.)
OWN_COLOURS |= {"shop-rack", "shop-rack-clothes"}
OWN_COLOURS |= {"desk-bell", "desk-bell-down", "eye-chart", "med-scale", "pills-strip"}     # (the Medical Center's desk bell, up and struck, its eye chart, tools/draw_eye_chart.py, its scale, its strip of tablets, 2026-12-07)
OWN_COLOURS |= {"coffee-saucer-bare", "coffee-saucer-empty"}     # (her saucer while the engineer has the cup, and with it drunk: tools by rule, assets/source/people/engineer-raw/cut.py, 2026-12-19)
OWN_COLOURS |= {"wedding-cake"}
OWN_COLOURS |= {"sunbather-12"}     # (deck 12's sunbather, at his game size and washed already: tries/sunbather-12/finish.py, 2026-12-17)
OWN_COLOURS |= {"desk-mic"}     # (Guest Services' paging microphone, the user, 2026-12-14: assets/source/guest-services/mic/)
OWN_COLOURS |= {"housekeeping-cart", "towel-stack-swan"}     # (the steward on his rounds made again, his cart NZ and its towel stack OG, the user, 2026-12-11: assets/source/people/rounds-raw/)
OWN_COLOURS |= {"linen-cart"} | {f"towelart-{n}" for n in ("elephant", "bear", "swan", "turtle", "dragon", "anteater", "alligator")}     # (deck 10's linen cart and the towel animals she folds at it, 10T and 10V, 2026-12-13: tries/towel-animals/)
OWN_COLOURS |= {"auction-cart"}     # (the way home's block 3, deck 8's evening art auction, the user's choice of three, 2026-12-03)
# Pictures kept on their whole canvas, not trimmed to what is drawn: the half of a thing drawn behind her that must stand
# where its front half stands (the fort's tunnel openings' dark, `pillow-fort-back`, and the fort itself, cut to one box: 2026-11-27).
KEEP_CANVAS = {"pillow-fort", "pillow-fort-back", "desk-mic"} | WHEEL | CUP
# A thing's twin with its light off: name -> (the lit thing, how far its reds are darkened toward a dull red).
DIM = {"warning-light-off": ("warning-light", 0.75)}
# Background things washed toward the wall behind them, as tools/wash_levels.py washes the ship's pieces: name ->
# (how far, the wall's colour). The walkway's recess wall is ShipScene's 0xc9ced3; decks 6 and 7 are at 20%.
WASH = {"lifejacket-box": (0.20, (0xc9, 0xce, 0xd3)),
        # (Deck 9 inside is at 35%, toward the corridor's wall, tools/build_ship_art.py's WALL.)
        "console-table": (0.35, (0xE9, 0xDF, 0xCC)),
        # (Splash Academy's castle taken down for the night, in the background (the user, 2026-11-27): 20%, deck 7's,
        # toward the room's sunny wall, #fbe9a6.)
        "pillow-castle-down": (0.20, (0xfb, 0xe9, 0xa6)),
        # (The bouquet's vase on cabin 8206's desk: "give the flowers a little wash", the user, 2026-12-17: 12%, toward the cabin's wall.)
        "bouquet-vase": (0.12, (0xec, 0xe3, 0xcf))}
# Pictures the user drew by hand in Paint, on a white ground (white is empty) or a magenta one (`MAGENTA`): name -> its
# file's stem. **Never written by a tool** (CLAUDE.md): his handheld (15), the user's own pixel edit of my 24 x 11,
# 2026-11-21; Bumbot's cat sticks (3, the snack), the user's edit of his close-up shrunk to 7 x 14 by majority (the
# user's C of three, 2026-12-02), in its own colours; her flag of Ukraine (9), the user's edit of its close-up shrunk to
# 10 x 16 with a 3 x 4 shield set by hand (their M1), in its own colours; her Casio clock (10, `bookmark-book` by name), the
# user's edit of its close-up shrunk to 10 x 10 by majority with a dark rim (their D), in its own colours.
# The coffee's cup on its saucer (`coffee-saucer`, what she carries from the Great Outdoors' station): the user's own Paint
# edit of the approved try (`tries/coffee-cup/`, try 6 without its grey tray), 2026-12-06, in its own colours.
# His guitar pick (16): the user's own Paint edit of its world picture, 8 x 9, 2026-12-15, in its own colours.
BY_HAND = {"handheld": "handheld-by-hand", "snack-tube": "snack-tube-by-hand", "flag-ua": "flag-ua-by-hand",
           "bookmark-book": "bookmark-book-by-hand", "coffee-saucer": "coffee-cup-by-hand",
           "desk-bell": "desk-bell-by-hand", "guitar-pick": "guitar-pick-by-hand",
           "bouquet-vase": "bouquet-vase-by-hand"}     # (the wedding bouquet in its teal vase, cabin 8206's desk, 12Y and the user's own pixels, 2026-12-17: tries/bouquet-vase/)
MAGENTA = {"snack-tube-by-hand", "flag-ua-by-hand", "bookmark-book-by-hand", "coffee-cup-by-hand", "desk-bell-by-hand", "guitar-pick-by-hand", "bouquet-vase-by-hand"}


def by_hand(path):
    img = Image.open(path).convert("RGBA")
    empty = (255, 0, 255) if path.stem in MAGENTA else (255, 255, 255)
    img.putdata([(0, 0, 0, 0) if p[:3] == empty else p for p in img.get_flattened_data()])
    return img.crop(img.getbbox())


def seam_shrink(img, n, outline):
    """The picture (square) n x n: a box with a fifth or so of the seam's whites in it is seam,
    otherwise the colour most of it has; clear where most of the box is clear. Then a one px
    outline round it, not on the corners."""
    import colorsys
    side = max(img.width, img.height)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.alpha_composite(img, (0, 0))
    seam = lambda c: (lambda h, s, v: s < 0.25 and v > 0.55)(*colorsys.rgb_to_hsv(*[k / 255 for k in c[:3]]))
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    for oy in range(n):
        for ox in range(n):
            box = [sq.getpixel((x, y)) for y in range(int(oy * side / n), int((oy + 1) * side / n))
                   for x in range(int(ox * side / n), int((ox + 1) * side / n))]
            solid = [c for c in box if c[3] > 128]
            if len(solid) < len(box) / 2:
                continue
            white = [c for c in solid if seam(c)]
            if len(white) >= 0.12 * len(solid):
                out.putpixel((ox, oy), (244, 244, 232, 255))
            else:
                counts = {}
                for c in solid:
                    if not seam(c):
                        counts[c] = counts.get(c, 0) + 1
                out.putpixel((ox, oy), max(counts, key=counts.get))
    ring = Image.new("RGBA", (n + 2, n + 2), (0, 0, 0, 0))
    ring.alpha_composite(out, (1, 1))
    edge = tuple(bytes.fromhex(outline)) + (255,)
    done = ring.copy()
    for y in range(n + 2):
        for x in range(n + 2):
            if not ring.getpixel((x, y))[3] and any(0 <= x + dx < n + 2 and 0 <= y + dy < n + 2 and ring.getpixel((x + dx, y + dy))[3]
                                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                done.putpixel((x, y), edge)
    return done


def majority_shrink(img, w, h):
    """Each pixel of the w x h picture takes the colour most of its box in `img` has, or stays
    clear when most of the box is clear."""
    px = img.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out.load()
    sx, sy = img.width / w, img.height / h
    for y in range(h):
        for x in range(w):
            seen, total = {}, 0
            for yy in range(int(y * sy), max(int(y * sy) + 1, int((y + 1) * sy))):
                for xx in range(int(x * sx), max(int(x * sx) + 1, int((x + 1) * sx))):
                    r, g, b, a = px[xx, yy]
                    total += 1
                    if a >= 128:
                        seen[(r, g, b)] = seen.get((r, g, b), 0) + 1
            if seen and sum(seen.values()) * 2 >= total:
                op[x, y] = max(seen, key=seen.get) + (255,)
    return out


def piece(path, name=None):
    name = name or path.stem
    img = Image.open(path).convert("RGBA")
    if path.stem.endswith("-by-hand") and path.parent == CLOSEUPS:
        img.putdata([(0, 0, 0, 0) if p[:3] == (255, 0, 255) else p for p in img.get_flattened_data()])
    if name not in KEEP_CANVAS:
        img = img.crop(img.getbbox())
    path = Path(name + ".png")       # (the options below go by the thing's name, wherever its picture is)
    if path.stem in CROP:
        img = img.crop(CROP[path.stem])
        img = img.crop(img.getbbox())
    if path.stem in CUT_ROWS:
        for y0, y1 in reversed(CUT_ROWS[path.stem]):
            cut = Image.new("RGBA", (img.width, img.height - (y1 - y0)), (0, 0, 0, 0))
            cut.alpha_composite(img.crop((0, 0, img.width, y0)), (0, 0))
            cut.alpha_composite(img.crop((0, y1, img.width, img.height)), (0, y0))
            img = cut
    h = SCALE.get(path.stem)
    if path.stem in SEAM:
        img = seam_shrink(img, h, SEAM[path.stem])
    elif h and h != img.height:
        w = max(1, round(img.width * h / img.height))
        img = majority_shrink(img, w, h) if path.stem in BY_MAJORITY else img.resize((w, h), Image.BOX)
        # Box resampling leaves soft edges: alpha back to on or off.
        px = img.load()
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 255 if a >= 128 else 0)
    # (The tennis ball keeps its own felt's colours, as the user chose it: on the palette its
    # fluorescent yellow went dull.)
    if path.stem not in SEAM and path.stem not in OWN_COLOURS:
        img = palettize(img)
    if path.stem in LEAN:
        every = LEAN[path.stem]
        reach = (img.height - 1) // every
        leant = Image.new("RGBA", (img.width + reach, img.height), (0, 0, 0, 0))
        for y in range(img.height):
            leant.alpha_composite(img.crop((0, y, img.width, y + 1)), (reach - (img.height - 1 - y) // every, y))
        img = leant
    swaps = {tuple(bytes.fromhex(k)): tuple(bytes.fromhex(v)) for k, v in RECOLOUR.get(path.stem, {}).items()}
    if swaps:
        px = img.load()
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = px[x, y]
                if a and (r, g, b) in swaps:
                    px[x, y] = swaps[(r, g, b)] + (a,)
    # (A shrunk close-up can leave an empty row or column at its edge: trimmed, or it would stand a px
    # off what holds it.)
    if name in FROM_CLOSEUP:
        img = img.crop(img.getbbox())
    if name in OUTLINE:
        img = outlined(img, OUTLINE[name])
    for (x, y), c in MEND.get(name, {}).items():
        img.putpixel((x, y), tuple(bytes.fromhex(c)) + (255,))
    return washed(img, name)


def outlined(img, colour):
    """A one px ring round what is drawn, not on its corners."""
    w, h = img.size
    ring = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    ring.alpha_composite(img, (1, 1))
    out, c = ring.copy(), tuple(bytes.fromhex(colour)) + (255,)
    for y in range(h + 2):
        for x in range(w + 2):
            if not ring.getpixel((x, y))[3] and any(0 <= x + dx < w + 2 and 0 <= y + dy < h + 2 and ring.getpixel((x + dx, y + dy))[3]
                                                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.putpixel((x, y), c)
    return out


def washed(img, name):
    if name in WASH:
        k, wall = WASH[name]
        img.putdata([(*(round(c + (w - c) * k) for c, w in zip(p[:3], wall)), p[3]) if p[3] else p
                     for p in img.get_flattened_data()])
    return img


def build():
    pieces = [(p.stem, piece(p)) for p in sorted(SRC.glob("*.png")) if p.stem not in SKIP and p.stem not in BY_HAND and p.stem not in BY_HAND.values()]
    pieces += [(name, washed(by_hand(SRC / f"{stem}.png"), name)) for name, stem in BY_HAND.items()]
    # (A close-up the user finished by hand is read from their file, magenta empty: her massage pad's.)
    pieces += [(name, piece(CLOSEUPS / f"{src}.png" if (CLOSEUPS / f"{src}.png").exists() else CLOSEUPS / f"{src}-by-hand.png", name))
               for name, src in FROM_CLOSEUP.items()]
    lit = dict(pieces)
    for name, (src, k) in DIM.items():
        off = lit[src].copy()
        off.putdata([(round(p[0] * (1 - k) + 0x5a * k), round(p[1] * (1 - k) + 0x1c * k), round(p[2] * (1 - k) + 0x22 * k), p[3])
                     if p[3] and p[0] > p[1] + 40 and p[0] > p[2] + 40 else p for p in off.get_flattened_data()])
        pieces.append((name, off))
    pieces.sort(key=lambda t: t[0])
    width = sum(im.width + 2 for _, im in pieces)
    height = max(im.height for _, im in pieces)
    sheet = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    frames, x = {}, 0
    for name, im in pieces:
        sheet.alpha_composite(im, (x, 0))
        frames[name] = {"frame": {"x": x, "y": 0, "w": im.width, "h": im.height}, "rotated": False, "trimmed": False,
                        "spriteSourceSize": {"x": 0, "y": 0, "w": im.width, "h": im.height},
                        "sourceSize": {"w": im.width, "h": im.height}}
        x += im.width + 2
    sheet.save(OUT / "things.png")
    (OUT / "things.json").write_text(json.dumps({"frames": frames, "meta": {"image": "things.png"}}, indent=1), encoding="utf-8")
    print("wrote assets/sprites/things.png:", ", ".join(f"{n} {im.width}x{im.height}" for n, im in pieces))
    # The flower frame round the screen while she carries the vase (delivery 1, the user's choice; `delivery/`): the
    # screen's own size, in its own colours, as it is.
    shutil.copyfile(SRC / "delivery" / "frame.png", OUT / "flower-frame.png")
    if "--preview" in sys.argv:
        out = sys.argv[sys.argv.index("--preview") + 1]
        big = Image.new("RGBA", sheet.size, (150, 160, 175, 255))
        big.alpha_composite(sheet)
        big.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(out)


if __name__ == "__main__":
    build()
