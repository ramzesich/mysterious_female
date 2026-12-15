"""Draws the plan's rooms by hand (GAME_DESIGN.md §6.1.12; docs/population.md): the small rooms
behind doors, each shown in the corridor's place with the deck dimmed round it (the user's rule for
rooms, CLAUDE.md). One picture per room, assets/ship/rooms/<id>.png, as wide as tools/population.py's
ROOMS says and 144 px tall (128 of wall, 16 of floor slab); each door back out is where the room's
`doors` put it (the first at 59 px), cut from the ship's atlas.

    python tools/draw_rooms.py [id ...] [--preview out.png]

Run after tools/build_ship_art.py (it uses the atlas). A room with no drawing here stays bare in
the game (src/world/world.js draws walls and doors).
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from palettize import palettize
from draw_lifeboat import PORTHOLES
from population import ROOMS, LINEN

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "ship" / "rooms"
H, FLOOR = 144, 128
DOOR_X = 59

INK = "#2e222f"
WHITE, PALE, GREY, SLATE, DARK = "#ffffff", "#c7dcd0", "#9babb2", "#625565", "#3e3546"
STEEL, STEEL_SEAM, STEEL_SHADE = "#dfe8e2", "#c7dcd0", "#b8c9bf"
TUBE = "#fbff86"
WOOD, WOOD_DARK, WOOD_LIGHT = "#ab947a", "#7a4528", "#d8b29a"
CREAM, CREAM_SHADE = "#f3ecdd", "#d8cdb8"
BLUE, BLUE_LIGHT, NAVY = "#4d9be6", "#8fd3ff", "#323353"
RED, ORANGE, YELLOW, GREEN, TEAL = "#ae2334", "#f28c28", "#f9c22b", "#1ebc73", "#0b5e65"
PINK, MAUVE = "#f68181", "#905ea9"
SLAB = "#8e98a3"

_atlas = None


def atlas(frame):
    """A piece of the ship's atlas (tools/build_ship_art.py)."""
    global _atlas
    if _atlas is None:
        _atlas = (Image.open(ROOT / "assets" / "ship" / "ship.png").convert("RGBA"),
                  json.loads((ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf-8"))["frames"])
    img, frames = _atlas
    f = frames[frame]["frame"]
    return img.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


def redecorated(name, R):
    """A room as drawn here, then redecorated (the user's choices of 2026-11-24): tools/redecorate_rooms.py lays the
    generated look over it, keeping its doors, floor and generated pieces as drawn here (the guest cabins, take 3, their
    balcony doors' glass cleared for the live view; the pantry, B)."""
    import redecorate_rooms as Rd
    base = R.save(name)
    im = Rd.pantry(base) if name == "pantry" else Rd.cabin(name, base)
    im.save(OUT / f"{name}.png")
    return im


def stand(im, frame, x, dy=0, flip=False):
    """A piece standing at x (its middle), its foot `dy` px over the floor."""
    piece = atlas(frame)
    if flip:
        piece = piece.transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(piece, (x - piece.width // 2, FLOOR - dy - piece.height))
    return piece.size


def on_bed(room, frame, x, dy, name):
    """The pixels of a piece stood in a room (`stand`), cut from the finished room picture: a picture of the
    room's size with only those, which the game draws over her while she stands on the room's bed."""
    piece = atlas(frame)
    x0, y0 = x - piece.width // 2, FLOOR - dy - piece.height
    over = Image.new("RGBA", room.size)
    for y in range(piece.height):
        for x1 in range(piece.width):
            if piece.getpixel((x1, y))[3]:
                over.putpixel((x0 + x1, y0 + y), room.getpixel((x0 + x1, y0 + y)))
    over.save(OUT / f"{name}.png")


# Every room she can enter is washed out a little toward its wall above the floor, as cabin 8206 is
# (tools/draw_cabin.py's WASH; the user, 2026-11-15): its furniture is background, never to read as
# something to use. What she does use keeps its full colours, every door above all, which stands out
# a little as something to use: the doors, the balcony doors and their curtains, the nook's way out,
# her mirror (`Room.full`).
WASH = 0.3


class Room:
    def __init__(self, width, wall, seam, ceiling=WHITE, skirting=GREY, floor=GREY, fleck=SLATE, pitch=48):
        self.w = width
        self.wall = wall
        self.washed = True          # washed as above
        self.full = []              # boxes (x0, y0, x1, y1) kept in full colour
        self.full_px = set()        # single pixels kept in full colour (a piece's own, not the wall round it)
        self.front = set()          # pixels drawn in front of the things in the room (`in_front`)
        self.im = Image.new("RGBA", (width, H), wall)
        self.d = ImageDraw.Draw(self.im)
        r = self.r
        r(0, 0, width - 1, 7, ceiling)
        r(0, 8, width - 1, 8, seam)
        for x in range(0, width, pitch):
            r(x, 9, x, FLOOR - 5, seam)
        r(0, FLOOR - 4, width - 1, FLOOR - 1, skirting)
        r(0, FLOOR, width - 1, FLOOR + 3, floor)
        for x in range(2, width, 7):
            self.d.point((x, FLOOR + 1 + (x * 5) % 3), fill=fleck)
        r(0, FLOOR + 4, width - 1, H - 2, SLAB)
        r(0, H - 1, width - 1, H - 1, "#6f7882")

    def r(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0, y0, x1, y1], fill=c)

    def box(self, x0, y0, x1, y1, fill, edge=INK):
        self.d.rectangle([x0, y0, x1, y1], fill=fill, outline=edge)

    def tube(self, x, w=40):
        """A fluorescent tube in its fitting on the ceiling."""
        self.r(x, 5, x + w, 7, GREY)
        self.r(x + 2, 7, x + w - 2, 8, TUBE)

    def pipe(self, y=11, c=GREY):
        self.r(0, y, self.w - 1, y + 1, c)
        self.r(0, y, self.w - 1, y, PALE)

    def door(self, x=DOOR_X, frame="door-crew"):
        w, h = stand(self.im, frame, x)
        self.full.append((x - w // 2 - 1, FLOOR - h - 1, x + w // 2 + 1, FLOOR - 1))

    def shelves(self, x0, x1, ys, post=SLATE, board=GREY):
        """An open shelf unit: two uprights, a board at each y (its top)."""
        for x in (x0, x1):
            self.r(x, ys[0] - 14, x + 1, FLOOR - 1, post)
        for y in ys:
            self.r(x0, y, x1 + 1, y + 2, board)
            self.r(x0, y + 2, x1 + 1, y + 2, post)

    def crate(self, x, bottom, w=22, h=16, fill=WOOD, slat=WOOD_DARK):
        self.box(x, bottom - h, x + w, bottom, fill, INK)
        self.r(x + 1, bottom - h + 4, x + w - 1, bottom - h + 4, slat)
        self.r(x + 1, bottom - 5, x + w - 1, bottom - 5, slat)
        self.r(x + w // 2, bottom - h + 1, x + w // 2, bottom - 1, slat)

    def sack(self, x, bottom, w=16, h=14, fill=CREAM_SHADE):
        self.d.rounded_rectangle([x, bottom - h, x + w, bottom], radius=4, fill=fill, outline=INK)
        self.r(x + w // 2 - 2, bottom - h - 2, x + w // 2 + 2, bottom - h + 1, WOOD)

    def jars(self, x0, x1, bottom, colours, step=7):
        for i, x in enumerate(range(x0, x1 - 4, step)):
            c = colours[i % len(colours)]
            self.r(x, bottom - 8, x + 4, bottom, c)
            self.r(x, bottom - 9, x + 4, bottom - 8, WHITE)
            self.d.point((x + 1, bottom - 6), fill=WHITE)

    def boxes(self, x0, x1, bottom, colours, w=12, h=10):
        for i, x in enumerate(range(x0, x1 - w, w + 2)):
            c = colours[i % len(colours)]
            hh = h + (i * 3) % 4
            self.box(x, bottom - hh, x + w, bottom, c, INK)
            self.r(x + 2, bottom - hh + 3, x + w - 2, bottom - hh + 4, WHITE)

    def poster(self, x, y, w, h, colours):
        self.box(x, y, x + w, y + h, colours[0], INK)
        self.r(x + 2, y + 2, x + w - 2, y + h // 2, colours[1])
        self.r(x + 3, y + h - 6, x + w - 3, y + h - 5, colours[2])
        self.r(x + 3, y + h - 3, x + w - 6, y + h - 3, colours[2])

    def save(self, name):
        """Snapped to the palette, but for the colours in `keep` (a passenger cabin's cream wall, which
        is the corridors' and cabin 8206's, and is not in the palette)."""
        OUT.mkdir(parents=True, exist_ok=True)
        out = palettize(self.im)
        keep = {tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in getattr(self, "keep", ())}
        if keep:
            src, dst = self.im.load(), out.load()
            for y in range(out.height):
                for x in range(out.width):
                    if src[x, y][:3] in keep:
                        dst[x, y] = src[x, y]
        if self.washed:
            self.wash(out)
        out.save(OUT / f"{name}.png")
        # Its pixels in front of what lies in the room (a bowl's side before its tangerines): a
        # picture of the room's size with only those, which the game draws over them.
        front = OUT / f"{name}-front.png"
        if self.front:
            over = Image.new("RGBA", out.size)
            for p in self.front:
                over.putpixel(p, out.getpixel(p))
            over.save(front)
        elif front.exists():
            front.unlink()
        return out

    def in_front(self, draw):
        """Draws with `draw()` and marks what it changed as in front of the things in the room."""
        before = self.im.copy()
        draw()
        a, b = before.load(), self.im.load()
        self.front |= {(x, y) for y in range(self.im.height) for x in range(self.w) if a[x, y] != b[x, y]}

    def wash(self, out):
        """Fades everything above the floor toward the wall, after the palette (which would pull the
        faded colours back), but for the boxes in `full`."""
        px = out.load()
        w = tuple(int(self.wall[i:i + 2], 16) for i in (1, 3, 5))
        for y in range(FLOOR):
            for x in range(out.width):
                if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in self.full) or (x, y) in self.full_px:
                    continue
                c = px[x, y]
                px[x, y] = (*(round(v + (k - v) * WASH) for v, k in zip(c[:3], w)), c[3])


# --- Region 1's rooms (decks 4 and 5) --------------------------------------------------------------

def laundry(width):
    """The laundry, deck 4 (population: `room_laundry`): washers and dryers, the chute's mouth in the
    ceiling over a cart of towels (she lands in it), a folding table, a shelf with a tangerine."""
    R = Room(width, STEEL, STEEL_SEAM, floor="#92a984", fleck="#547e64", pitch=40)
    r, box, d = R.r, R.box, R.d
    R.pipe()
    R.pipe(15, PALE)
    for x in (30, 150, 262):
        R.tube(x)
    R.door()
    # Three washers, round glass doors with blue water behind; a dryer stacked on the last two.
    for i, x in enumerate((84, 112, 140)):
        box(x, FLOOR - 34, x + 26, FLOOR - 5, WHITE)
        r(x + 2, FLOOR - 32, x + 24, FLOOR - 28, PALE)
        r(x + 19, FLOOR - 31, x + 22, FLOOR - 29, (GREEN, YELLOW, RED)[i])
        d.ellipse([x + 5, FLOOR - 25, x + 21, FLOOR - 9], fill=SLATE, outline=INK)
        d.ellipse([x + 7, FLOOR - 23, x + 19, FLOOR - 11], fill=BLUE)
        d.arc([x + 8, FLOOR - 22, x + 18, FLOOR - 12], 200, 300, fill=BLUE_LIGHT)
        r(x, FLOOR - 5, x + 26, FLOOR - 5, GREY)
    for x in (112, 140):
        box(x, FLOOR - 64, x + 26, FLOOR - 35, PALE)
        d.ellipse([x + 5, FLOOR - 59, x + 21, FLOOR - 43], fill=DARK, outline=INK)
        d.ellipse([x + 8, FLOOR - 56, x + 18, FLOOR - 46], fill=SLATE)
        r(x + 2, FLOOR - 63, x + 24, FLOOR - 61, GREY)
    # Steam from a pipe joint over them.
    for x, y in ((120, 22), (124, 18), (130, 21), (152, 20), (156, 17)):
        d.ellipse([x, y, x + 5, y + 4], fill=WHITE)
    # The chute's outlet coming down out of the ceiling, and under it the laundry cart heaped with towels: both generated
    # (the user, 2026-11-24, "Regenerate the shaft exit in the laundry room and position it properly against the level
    # of the ceiling", "Regenerate a proper stack of laundry"; drawn here in code until then): cut by
    # tools/build_laundry_chute.py, laid in where `assets/ship/chute/chute.json` says, the cart straight under it.
    chute = json.loads((ROOT / "assets" / "ship" / "chute" / "chute.json").read_text(encoding="utf-8"))
    src = ROOT / "assets" / "source" / "ship" / "laundry-chute"
    o = chute["outlet"]
    piece = Image.open(src / "outlet.png").convert("RGBA")
    R.im.alpha_composite(piece, (o["x"], o["y"]))
    # (In its own colours and unwashed, its own pixels only: put on the palette and washed toward the wall, its steel
    # duct went as white as the ceiling it comes out of.)
    pp = piece.load()
    own = {pp[x, y][:3] for y in range(piece.height) for x in range(piece.width) if pp[x, y][3] > 128}
    R.keep = list(getattr(R, "keep", ())) + ["#%02x%02x%02x" % c for c in own]
    R.full_px |= {(o["x"] + x, o["y"] + y) for y in range(piece.height) for x in range(piece.width) if pp[x, y][3] > 128}
    cart = Image.open(src / "cart.png").convert("RGBA")
    R.im.alpha_composite(cart, (LINEN["laundry_cart"] - cart.width // 2, FLOOR - cart.height))
    # A shelf of detergent on the wall (the tangerine sits on it, 46 px up), and the folding table.
    r(236, FLOOR - 46, 268, FLOOR - 44, GREY)
    r(236, FLOOR - 44, 268, FLOOR - 44, SLATE)
    for x, c in ((238, BLUE), (258, ORANGE)):
        r(x, FLOOR - 56, x + 6, FLOOR - 47, c)
        r(x + 1, FLOOR - 58, x + 4, FLOOR - 56, WHITE)
    box(270, FLOOR - 30, 326, FLOOR - 27, WHITE)
    for x in (273, 322):
        r(x, FLOOR - 27, x + 1, FLOOR - 1, GREY)
    for x, n in ((276, 4), (290, 3), (306, 5)):
        for k in range(n):
            d.rounded_rectangle([x, FLOOR - 35 - k * 4, x + 11, FLOOR - 31 - k * 4], radius=1,
                                fill=(WHITE, BLUE_LIGHT)[(x + k) % 2], outline=GREY)
    # Redecorated (the user's choice of 2026-11-24): tools/redecorate_rooms.py lays the generated look over all this,
    # keeping the door, the outlet, the cart and the floor as drawn here.
    from redecorate_rooms import laundry as redecorate
    im = redecorate(R.save("laundry"))
    im.save(OUT / "laundry.png")
    return im


def store(width):
    """The dry store, deck 4 (`room_store`): shelves of boxes, jars and sacks, crates of tangerines."""
    R = Room(width, "#c9c2b0", "#b3a995", ceiling=CREAM, skirting=WOOD_DARK, floor=SLAB, fleck=SLATE, pitch=60)
    R.tube(60)
    R.tube(160)
    R.door()
    R.shelves(84, 232, [FLOOR - 96, FLOOR - 68, FLOOR - 40], post=WOOD_DARK, board=WOOD)
    R.boxes(88, 150, FLOOR - 96, [ORANGE, BLUE, CREAM])
    R.jars(156, 230, FLOOR - 96, [RED, YELLOW, GREEN])
    R.jars(88, 130, FLOOR - 68, [YELLOW, ORANGE])
    R.boxes(136, 230, FLOOR - 68, [CREAM, TEAL, PINK])
    # The shelf at 40 px: sacks, and the two crates the tangerines lie on (at 150 and 159).
    R.sack(90, FLOOR - 40)
    R.sack(108, FLOOR - 40, fill=CREAM)
    R.crate(194, FLOOR - 40, w=30, h=14)
    # On the floor under the shelves: big crates and a sack trolley's load.
    R.crate(90, FLOOR - 1, w=28, h=22)
    R.crate(122, FLOOR - 1, w=24, h=18)
    R.sack(184, FLOOR - 1, w=20, h=18)
    R.sack(206, FLOOR - 1, w=20, h=16, fill=CREAM)
    # A low crate standing out from the shelves, its top 40 px up... no: the tangerines rest on the
    # 40 px shelf between the sacks and the crate.
    R.poster(20, 40, 22, 28, [WHITE, "#f3ecdd", SLATE])
    # Redecorated (the user's choice of 2026-11-24, A): tools/redecorate_rooms.py lays the generated look over all this,
    # keeping the door and the floor as drawn here.
    from redecorate_rooms import store as redecorate
    im = redecorate(R.save("store"))
    im.save(OUT / "store.png")
    return im


def smcabin(width):
    """The stage manager's cabin, deck 4 (`room_sm_cabin`): a bunk, show posters, a desk with his
    headset's charger, a shelf (50 px up) where his pills stand."""
    R = Room(width, "#e6dcc8", "#d8cdb8", ceiling=CREAM, skirting=WOOD, floor="#4d65b4", fleck=NAVY, pitch=240)
    R.washed = True
    r, box, d = R.r, R.box, R.d
    r(98, 5, 126, 8, CREAM_SHADE)
    r(102, 8, 122, 9, TUBE)
    R.door(frame="door-cabin")
    # Show posters over the desk.
    R.poster(84, 30, 24, 32, [RED, YELLOW, WHITE])
    R.poster(112, 26, 24, 32, [NAVY, PINK, WHITE])
    R.poster(140, 34, 20, 26, [TEAL, ORANGE, WHITE])
    # The desk: a lamp, papers, a mug.
    box(86, FLOOR - 30, 134, FLOOR - 27, WOOD)
    for x in (88, 131):
        r(x, FLOOR - 27, x + 1, FLOOR - 1, WOOD_DARK)
    r(92, FLOOR - 32, 106, FLOOR - 31, WHITE)
    r(118, FLOOR - 36, 122, FLOOR - 31, RED)
    r(110, FLOOR - 40, 111, FLOOR - 31, DARK)
    r(106, FLOOR - 43, 114, FLOOR - 40, YELLOW)
    stand(R.im, "office-chair", 112)
    # The shelf, 50 px up, books on it; the pills stand at 170.
    r(150, FLOOR - 50, 196, FLOOR - 48, WOOD)
    r(150, FLOOR - 48, 196, FLOOR - 48, WOOD_DARK)
    for x, c, hh in ((152, RED, 12), (156, BLUE, 10), (160, GREEN, 13), (182, MAUVE, 11), (186, ORANGE, 12), (190, NAVY, 9)):
        r(x, FLOOR - 50 - hh, x + 3, FLOOR - 51, c)
    # The bunk: two berths, curtains drawn back, a ladder.
    box(162, FLOOR - 44, 232, FLOOR - 1, WOOD_DARK)
    r(164, FLOOR - 42, 230, FLOOR - 24, "#e6dcc8")
    r(164, FLOOR - 21, 230, FLOOR - 3, "#e6dcc8")
    for y in (FLOOR - 28, FLOOR - 8):
        r(166, y, 228, y + 4, BLUE)
        r(166, y - 5, 182, y - 1, WHITE)
    r(164, FLOOR - 24, 230, FLOOR - 22, WOOD)
    r(214, FLOOR - 42, 215, FLOOR - 3, GREY)
    r(220, FLOOR - 42, 221, FLOOR - 3, GREY)
    for y in range(FLOOR - 38, FLOOR - 4, 8):
        r(214, y, 221, y, GREY)
    return redecorated("smcabin", R)


def crewcabin(width):
    """Her own crew cabin, deck 3 (the user, 2026-11-14: where the game starts): small and plain. By
    the wall forward of the door her standing mirror, turned to the room (the user, with the
    intro: she stands by it as the game opens); by the door her spare uniform and the life
    jackets' shelf; a desk under Ukraine's flag with the trident (the user: in the wall mirror's
    place, over the desk's middle, its colours a little muted so it sits back on the wall),
    a bowl on it (its three tangerines are the game's own, to take); her bed, for one, an orange blanket on it, a suitcase under it
    (the porthole that was between them is gone: the user); over the bed a picture of Bumbot by a bowl of fruit. The wallpaper has a small pattern (the user: "add
    some texture"): pinstripes and sprigs, a shade off the wall each way."""
    WALL, STRIPE, SPRIG = "#c7dcd0", "#bbd2c5", "#d6e7dd"
    GLASS = "#b7dff2"
    R = Room(width, WALL, "#b8c9bf", ceiling=CREAM, skirting=GREY, floor="#7c93a0", fleck="#625565", pitch=240)
    R.keep = (WALL, STRIPE, SPRIG, GLASS, BUMBOT_EYES, BUMBOT_GROUND, *TANGERINE_COLOURS.values())
    R.washed = True
    R.full += [(3, FLOOR - 70, 24, FLOOR - 1)]           # her mirror (`mirror` in tools/population.py)
    r, box, d = R.r, R.box, R.d
    # The wallpaper: a pinstripe every 8 px, a sprig between them every 12 px down, row about.
    for x in range(4, width, 8):
        r(x, 9, x, FLOOR - 5, STRIPE)
    for i, x in enumerate(range(8, width, 8)):
        for y in range(14 + (i % 2) * 6, FLOOR - 8, 12):
            d.point((x, y), fill=SPRIG)
            d.point((x - 1, y + 1), fill=SPRIG)
            d.point((x + 1, y + 1), fill=SPRIG)
            d.point((x, y + 2), fill=STRIPE)
    R.pipe(11)
    R.tube(96, 36)
    R.door(frame="door-crew")
    # Hooks by the door: her spare uniform shirt on a hanger, the life jackets on their shelf above.
    r(82, 30, 100, 31, SLATE)
    for x, c in ((84, ORANGE), (92, ORANGE)):
        box(x, 21, x + 6, 29, c, INK)
        r(x + 2, 24, x + 4, 25, WHITE)
    r(86, 40, 98, 41, SLATE)                                   # the rail
    d.line([(88, 44), (92, 41), (96, 44)], fill=SLATE)         # the hanger
    box(86, 44, 98, 66, WHITE, GREY)                           # the shirt
    r(91, 44, 93, 47, PALE)
    r(86, 44, 88, 52, PALE)
    r(96, 44, 98, 52, PALE)
    r(89, 50, 91, 51, NAVY)                                    # her name badge
    # Her standing mirror, by the wall forward of the door: a tall glass in a wooden frame,
    # hung between two posts on feet, seen a little from its side (its far edge, the right one,
    # a touch shorter: the user had it turned this way, made taller and its slant gentler).
    top, foot = FLOOR - 69, FLOOR - 8
    for x in (5, 22):                                          # the posts, a knob on each
        r(x, FLOOR - 44, x + 1, FLOOR - 3, WOOD_DARK)
        r(x - 2, FLOOR - 2, x + 3, FLOOR - 1, WOOD_DARK)       # its foot
        r(x, FLOOR - 46, x + 1, FLOOR - 45, WOOD)
    r(7, FLOOR - 4, 21, FLOOR - 4, WOOD_DARK)                  # the stretcher between them
    d.polygon([(8, top), (20, top + 2), (20, foot - 2), (8, foot)], fill=WOOD, outline=WOOD_DARK)
    d.polygon([(10, top + 3), (18, top + 4), (18, foot - 4), (10, foot - 3)], fill=GLASS)
    for x, y in ((8, top), (20, top + 2), (20, foot - 2), (8, foot)):
        d.point((x, y), fill=WALL)                             # its corners rounded
    d.line([(12, top + 30), (16, top + 12)], fill=WHITE)       # the light on the glass
    d.line([(11, top + 44), (15, top + 32)], fill=WHITE)
    d.line([(10, foot - 4), (18, foot - 5)], fill=BLUE_LIGHT)
    for x in (6, 21):
        d.point((x, FLOOR - 38), fill=YELLOW)                  # the pivots' brass
    # The desk: over it Ukraine's flag with the trident, pinned flat to the wall; a lamp, a bowl
    # of tangerines, a mug; the chair pushed in.
    fx, fy = 107, 34
    R.full.append((fx, fy, fx + 31, fy + 21))
    # (Generated on its own, the user, 2026-11-25: "Please regenerate the Ukrainian flag separately ... We need a UA flag
    # with the trident in the middle"; try 3 of three, `assets/source/ship/redeco/tries/flag/`, its blue made a row deeper
    # so that the line is at half height, "the separation between blue and yellow must be in the middle", the shield
    # centred on it (`flag-3-even.png`); muted a third toward the wall as the drawn one was, the user's choice.)
    flag = Image.open(ROOT / "assets" / "source" / "ship" / "redeco" / "flag-3-even.png").convert("RGBA")
    wall = tuple(int(WALL[k:k + 2], 16) for k in (1, 3, 5))
    flag = Image.fromarray(np.uint8(np.array(flag).astype(float) * [2 / 3, 2 / 3, 2 / 3, 1] + [*(c / 3 for c in wall), 0]))
    R.im.alpha_composite(flag, (fx, fy))
    R.keep = (*R.keep, *{"#%02x%02x%02x" % tuple(c) for c in np.array(flag)[:, :, :3].reshape(-1, 3)})      # (in its own colours, not the palette's)
    box(104, FLOOR - 30, 142, FLOOR - 27, WOOD, WOOD_DARK)
    for x in (106, 139):
        r(x, FLOOR - 26, x + 1, FLOOR - 1, WOOD_DARK)
    box(106, FLOOR - 26, 120, FLOOR - 16, WOOD, WOOD_DARK)     # its drawer
    r(111, FLOOR - 22, 115, FLOOR - 21, WOOD_LIGHT)
    r(108, FLOOR - 40, 109, FLOOR - 31, DARK)                  # the lamp
    r(105, FLOOR - 44, 113, FLOOR - 40, YELLOW)
    r(106, FLOOR - 39, 112, FLOOR - 39, ORANGE)
    # The bowl. Its three tangerines (two in it, one on top of them) are real ones now, hers to
    # take (the user, 2026-11-15: `tan_3_bowl_*` in tools/population.py, each where it was painted:
    # its 8 px cell's top left at (117, FLOOR - 41), (124, FLOOR - 41), (121, FLOOR - 46)); the
    # picture keeps the bowl, empty once they are taken.
    # (In front of them: they lie in it, behind its side. The user, 2026-11-16.)
    def bowl():
        r(117, FLOOR - 35, 132, FLOOR - 35, BLUE_LIGHT)            # the bowl's rim
        r(117, FLOOR - 34, 132, FLOOR - 33, BLUE)
        r(119, FLOOR - 32, 130, FLOOR - 31, BLUE)
        r(118, FLOOR - 32, 118, FLOOR - 32, BLUE)
        r(131, FLOOR - 32, 131, FLOOR - 32, BLUE)
        r(119, FLOOR - 31, 130, FLOOR - 31, "#4d65b4")
    R.in_front(bowl)
    box(136, FLOOR - 36, 139, FLOOR - 31, RED, INK)            # the mug
    stand(R.im, "chair", 128)
    # Over the bed, a picture of Bumbot (the user): him lying by a bowl of fruit, from their own
    # photo of him, in a wooden frame (tried a little smaller and put back as it was: the user).
    cat = bumbot_picture()
    px, py = 198 - (cat.width + 4) // 2, 46
    box(px, py, px + cat.width + 3, py + cat.height + 3, WOOD, WOOD_DARK)
    R.im.alpha_composite(cat, (px + 2, py + 2))
    r(px + cat.width // 2 + 1, py - 3, px + cat.width // 2 + 2, py - 1, SLATE)            # its nail
    # Her bed, for one (the user), its head aft: head and foot boards, the mattress on its rail, a
    # pillow, the orange blanket turned back at the top; her suitcase under it, her slippers by it.
    x0, x1 = 160, 234
    box(x1 - 5, FLOOR - 42, x1, FLOOR - 1, WOOD, WOOD_DARK)                # the head board
    box(x0, FLOOR - 30, x0 + 4, FLOOR - 1, WOOD, WOOD_DARK)                # the foot board
    box(x0 + 4, FLOOR - 17, x1 - 5, FLOOR - 13, WOOD, WOOD_DARK)           # the rail
    box(x0 + 5, FLOOR - 24, x1 - 6, FLOOR - 17, "#f2f6f6", GREY)           # the mattress
    d.rounded_rectangle([x1 - 25, FLOOR - 30, x1 - 7, FLOOR - 23], radius=3, fill=WHITE, outline=GREY)   # the pillow
    box(x0 + 5, FLOOR - 26, x1 - 28, FLOOR - 15, ORANGE, "#cd683d")        # the blanket, over the side
    r(x0 + 6, FLOOR - 25, x1 - 29, FLOOR - 25, YELLOW)
    box(x1 - 32, FLOOR - 26, x1 - 26, FLOOR - 15, YELLOW, "#cd683d")       # turned back
    for x in range(x0 + 12, x1 - 34, 10):
        r(x, FLOOR - 23, x, FLOOR - 17, "#cd683d")                          # its folds
    r(x0 + 5, FLOOR - 12, x1 - 6, FLOOR - 12, "#a9bdb2")                    # the shadow under the rail
    box(170, FLOOR - 11, 192, FLOOR - 2, TEAL, INK)
    r(172, FLOOR - 7, 190, FLOOR - 7, INK)
    r(180, FLOOR - 13, 183, FLOOR - 12, INK)
    for x in (200, 207):
        r(x, FLOOR - 2, x + 4, FLOOR - 1, PINK)
    return redecorated("crewcabin", R)       # (A, redrawn without his picture: tools/redecorate_rooms.py)


BUMBOT_EYES, BUMBOT_GROUND = "#cdd38a", "#f3ecdd"
# The game's tangerine (`FRUIT.tangerine` in src/textures.js, docs/plan-three-uses.md §1.7) and
# its colours.
TANGERINE = ["....K.KK..", "...KlKllK.", "..KollLK..", ".KoooooOK.", "KoohhooOOK", "KohoooooOK",
             "KOoOoooOOK", ".KOOOOOOK.", "..KOOOOK..", "...KKKK..."]
TANGERINE_COLOURS = {"K": "#2e222f", "o": "#fb6b1d", "O": "#ea4f36", "h": "#fdcbb0", "l": "#239063",
                     "L": "#165a4c"}


def game_tangerine(R, x, y):
    """The game's own tangerine, its 10 px cell's top left at (x, y)."""
    for j, row in enumerate(TANGERINE):
        for i, ch in enumerate(row):
            if ch != ".":
                R.d.point((x + i, y + j), fill=TANGERINE_COLOURS[ch])


def bumbot_picture():
    """The picture of Bumbot in her cabin, chosen by the user from six (2026-11-14): him lying by a
    bowl of fruit, PixelLab's pixel art (`image_to_pixelart`, 48 x 24, job 9597f74a) of the user's
    own photo of him, cut out of its room first (`assets/source/rooms/bumbot-by-the-bowl.png`; the
    photo itself stays in `reference/`). Brought to his own colours here: his fur to his sprite's
    blacks, his eyes (the two warm dots in his face) to the pale yellow-green of the photo, the
    wall behind him to one plain colour."""
    import colorsys
    src = Image.open(ROOT / "assets" / "source" / "rooms" / "bumbot-by-the-bowl.png").convert("RGB")
    blacks = [(0.0, (0x1b, 0x16, 0x1f)), (0.10, (0x2e, 0x22, 0x2f)), (0.26, (0x3e, 0x35, 0x46)), (0.5, (0x62, 0x55, 0x65)),
              (9.9, (0x62, 0x55, 0x65))]

    def black(l):
        for (a, ca), (b, cb) in zip(blacks, blacks[1:]):
            if l <= b:
                return tuple(round(ca[i] + (cb[i] - ca[i]) * (l - a) / (b - a)) for i in range(3))

    out, eyes = src.convert("RGBA"), []
    for y in range(src.height):
        for x in range(src.width):
            r, g, b = src.getpixel((x, y))
            hue, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
            if 12 <= x <= 21 and 7 <= y <= 10 and 15 <= hue * 360 <= 75 and s > 0.5 and v > 0.6:
                eyes.append((x, y))
            elif lum < 0.2:
                out.putpixel((x, y), (*black(lum * 1.6), 255))
    out = palettize(out)
    rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(out.height):
        for x in range(out.width):
            if min(out.getpixel((x, y))[:3]) > 190:
                out.putpixel((x, y), (*rgb(BUMBOT_GROUND), 255))
    for x, y in eyes:
        out.putpixel((x, y), (*rgb(BUMBOT_EYES), 255))
    # His outline on the left, above the eye, smoothed (the user, 2026-11-14): the ear's outer edge
    # runs down into the cheek's, where it stood a pixel in and left a notch at the eye.
    for y in (4, 5, 6):
        out.putpixel((12, y), (0x2e, 0x22, 0x2f, 255))
    return out


def pantry(width):
    """The pantry between the kitchens, deck 5 (`room_pantry`): a passage of shelves, jars and crates,
    a crew door at each end."""
    R = Room(width, "#d9dee0", "#c0c8cc", floor=SLAB, fleck=SLATE, pitch=36)
    R.pipe()
    R.tube(100)
    R.tube(190)
    R.door(DOOR_X)
    R.door(236)
    R.shelves(84, 210, [FLOOR - 100, FLOOR - 74, FLOOR - 48], post=SLATE, board=GREY)
    R.jars(88, 140, FLOOR - 100, [RED, YELLOW, GREEN, ORANGE])
    R.boxes(146, 208, FLOOR - 100, [CREAM, BLUE])
    R.boxes(88, 130, FLOOR - 74, [ORANGE, CREAM, TEAL])
    R.jars(136, 208, FLOOR - 74, [YELLOW, MAUVE, RED])
    R.sack(90, FLOOR - 48)
    R.jars(112, 150, FLOOR - 48, [GREEN, ORANGE])
    R.crate(160, FLOOR - 48, w=26, h=14)
    R.crate(88, FLOOR - 1, w=26, h=20)
    R.crate(118, FLOOR - 1, w=22, h=16)
    R.sack(150, FLOOR - 1, w=20, h=18)
    R.crate(176, FLOOR - 1, w=28, h=22)
    # Strings of onions and peppers hung from the pipe.
    for x, c in ((30, ORANGE), (36, RED), (260, RED), (268, YELLOW)):
        R.r(x, 13, x, 20, WOOD)
        for k in range(4):
            R.d.ellipse([x - 2, 20 + k * 5, x + 2, 24 + k * 5], fill=c)
    return redecorated("pantry", R)


def galley(width):
    """The Seven Seas' galley, deck 5 (`room_galley`): white tiles, the pass's counter, a range with
    pans hung over it, sacks of flour where the stage's trap door drops her."""
    R = Room(width, "#eef2f2", "#d9dee0", floor="#c7dcd0", fleck=GREY, pitch=16)
    r, box, d = R.r, R.box, R.d
    for y in range(24, FLOOR - 8, 16):
        r(0, y, width - 1, y, "#d9dee0")
    R.pipe()
    for x in (70, 170, 270):
        R.tube(x)
    R.door()
    # The pass: a steel counter with a heat lamp and plates under cloches.
    box(84, FLOOR - 32, 150, FLOOR - 28, GREY)
    box(86, FLOOR - 28, 148, FLOOR - 1, PALE)
    r(86, FLOOR - 16, 148, FLOOR - 15, GREY)
    for x in (92, 112, 132):
        d.pieslice([x, FLOOR - 42, x + 12, FLOOR - 24], 180, 360, fill=PALE, outline=INK)
        r(x - 1, FLOOR - 33, x + 13, FLOOR - 32, WHITE)
    r(84, 30, 150, 33, GREY)
    for x in (96, 116, 136):
        r(x, 33, x + 6, 36, ORANGE)
    # The range: burners, a stock pot, a hood, pans hung on a rail.
    box(160, FLOOR - 34, 226, FLOOR - 1, SLATE)
    r(162, FLOOR - 36, 224, FLOOR - 34, DARK)
    for x in (166, 186, 206):
        r(x, FLOOR - 26, x + 12, FLOOR - 20, DARK)
        d.ellipse([x + 3, FLOOR - 25, x + 9, FLOOR - 21], fill=ORANGE)
    box(170, FLOOR - 52, 188, FLOOR - 37, GREY)
    r(168, FLOOR - 53, 190, FLOOR - 51, PALE)
    for x, y in ((174, 62), (180, 66), (177, 71)):
        d.ellipse([x, FLOOR - y, x + 4, FLOOR - y + 3], fill=WHITE)
    d.polygon([(156, 22), (230, 22), (220, 36), (166, 36)], fill=GREY, outline=INK)
    r(160, 44, 226, 45, DARK)
    for x, w in ((196, 10), (210, 12)):
        r(x + w // 2, 45, x + w // 2, 50, DARK)
        d.ellipse([x, 50, x + w, 50 + w], fill=WOOD_DARK, outline=INK)
    # Flour sacks heaped by the wall (her soft landing from the trap door, at 200... the heap is at 240).
    R.sack(232, FLOOR - 1, w=22, h=16, fill=CREAM)
    R.sack(250, FLOOR - 1, w=22, h=16)
    R.sack(240, FLOOR - 15, w=22, h=14, fill=CREAM)
    # The trap door's shaft in the ceiling over them.
    box(232, 8, 268, 16, DARK)
    r(234, 14, 266, 16, INK)
    # A rack of ladles and a clock at the far end.
    r(290, 40, 326, 41, DARK)
    for x in range(294, 326, 8):
        r(x, 41, x, 54, GREY)
        d.ellipse([x - 2, 54, x + 2, 58], fill=GREY)
    d.ellipse([300, 20, 314, 34], fill=WHITE, outline=INK)
    r(307, 24, 307, 27, INK)
    r(307, 27, 310, 27, INK)
    # Its door is at its aft end (the deck's last metres are structure): the whole room is mirrored.
    R.im = R.im.transpose(Image.FLIP_LEFT_RIGHT)
    R.full = [(width - 1 - x1, y0, width - 1 - x0, y1) for x0, y0, x1, y1 in R.full]
    # Redecorated (the user's choice of 2026-11-24, A): tools/redecorate_rooms.py lays the generated look over all this,
    # keeping the door and the floor as drawn here.
    from redecorate_rooms import galley as redecorate
    im = redecorate(R.save("galley"))
    im.save(OUT / "galley.png")
    return im


# --- Region 2's rooms (deck 6, the boat walkway) ----------------------------------------------------

def maid6(width):
    """A cabin being made up, deck 6 (population: `amb_maid`): the bed half made, a towel swan on it,
    the curtains open on the sea, a guest's suitcase on the rack. The stewardess stands at the bed's
    foot (150)."""
    R = Room(width, "#e6dcc8", "#d8cdb8", ceiling=CREAM, skirting=WOOD, floor="#0b8a8f", fleck=TEAL, pitch=240)
    R.washed = True
    r, box, d = R.r, R.box, R.d
    r(100, 5, 128, 8, CREAM_SHADE)
    r(104, 8, 124, 9, TUBE)
    R.door(frame="door-cabin-ajar")
    # The window on the sea, its curtains drawn back.
    box(176, 34, 226, 72, BLUE_LIGHT)
    r(177, 56, 225, 71, BLUE)
    r(177, 55, 225, 55, WHITE)
    for x in (184, 204, 215):
        r(x, 61 + x % 5, x + 5, 61 + x % 5, BLUE_LIGHT)
    r(200, 35, 201, 71, CREAM)
    for x0, x1 in ((168, 180), (222, 234)):
        box(x0, 30, x1, 78, MAUVE)
        r(x0 + 3, 32, x0 + 3, 76, PINK)
        r(x0 + 8, 32, x0 + 8, 76, "#6b3e75")
    r(164, 28, 238, 30, WOOD_DARK)
    # The luggage rack by the door, a suitcase on it; a picture over it.
    stand(R.im, "luggage-rack", 104)
    stand(R.im, "suitcase", 104, dy=20)
    stand(R.im, "picture-sea", 110, dy=74)
    # The bed, its foot toward the door: the duvet folded back half way, pillows, the towel swan.
    box(160, FLOOR - 13, 236, FLOOR - 1, WOOD_DARK)
    box(228, FLOOR - 40, 236, FLOOR - 1, WOOD)
    box(160, FLOOR - 21, 229, FLOOR - 13, WHITE)
    r(161, FLOOR - 14, 228, FLOOR - 14, PALE)
    box(160, FLOOR - 24, 196, FLOOR - 19, BLUE_LIGHT)
    r(161, FLOOR - 20, 195, FLOOR - 20, BLUE)
    d.rounded_rectangle([211, FLOOR - 28, 228, FLOOR - 21], radius=3, fill=WHITE, outline=GREY)
    d.rounded_rectangle([214, FLOOR - 33, 228, FLOOR - 27], radius=3, fill=WHITE, outline=GREY)      # (solid: it showed the wall through it, the user)
    stand(R.im, "towel-swan", 190, dy=21)
    # A bedside lamp on the wall over the pillows; fresh towels folded on a stool by the bed's foot.
    r(224, FLOOR - 62, 232, FLOOR - 55, YELLOW)
    r(227, FLOOR - 55, 229, FLOOR - 50, WOOD_DARK)
    box(126, FLOOR - 16, 142, FLOOR - 13, WOOD)
    for x in (128, 139):
        r(x, FLOOR - 13, x + 1, FLOOR - 1, WOOD_DARK)
    for k in range(3):
        d.rounded_rectangle([128, FLOOR - 21 - k * 4, 140, FLOOR - 17 - k * 4], radius=1, fill=(WHITE, BLUE_LIGHT, WHITE)[k], outline=GREY)
    # Redecorated (the user's choice of 2026-11-24, C): tools/redecorate_rooms.py lays the generated look over all this,
    # keeping the door, the floor and the generated pieces as drawn here.
    from redecorate_rooms import maid6 as redecorate
    out = redecorate(R.save("maid6"))
    out.save(OUT / "maid6.png")
    # The swan again, alone, drawn over her while she stands on the bed (the user, 2026-11-20: on the bed
    # the swan is in front of her; on the floor she is in front of it).
    on_bed(out, "towel-swan", 190, 21, "maid6-onbed")
    return out


SHAFT_ROW = 3       # the boathook's pole's first row in its picture (the oars' shafts are on rows 62 and 63)
LIFEBOAT_DOOR = 112   # (population.py's `door_x` for it: under the roof hatch's middle, tools/build_hatch.py)


def lifeboat(width):
    """Inside the one lifeboat whose hatch is open, on the boat walkway (population: `room_lifeboat`), as long as
    the boat it is seen in (408 px, the user, 2026-11-21: the inside is the whole boat, the hatch near its forward
    end): the orange hull's ribs, a bench with harnesses along its side, two oars in their brackets, portholes on
    the sea, life jackets, a ration box; the second book lies on the bench left of the ladder (46, 17 px up), the photo slot hangs
    where the forward oar's blade was, just under its shaft (228, its middle 50 px up)."""
    R = Room(width, "#f79617", "#cd683d", ceiling="#fbb954", skirting="#cd683d", floor=GREY, fleck=SLATE, pitch=30)
    r, box, d = R.r, R.box, R.d
    # The hull closes in at both ends: dark rounded corners under the canopy.
    for x0, x1, a0, a1 in ((-40, 40, 180, 270), (width - 41, width + 39, 270, 360)):
        d.pieslice([x0, 8, x1, 88], a0, a1, fill="#fbb954")
    r(0, 9, 3, FLOOR - 5, "#cd683d")
    r(width - 4, 9, width - 1, FLOOR - 5, "#cd683d")
    # A grab line along the canopy, a lamp in its cage over each half.
    r(20, 14, width - 21, 14, WHITE)
    for x in range(24, width - 20, 30):
        r(x, 12, x, 16, GREY)
    for lamp in (156, 288):
        box(lamp - 6, 9, lamp + 6, 15, DARK)
        r(lamp - 4, 11, lamp + 4, 13, TUBE)
    # The way out, since 2026-11-21 (the user: "Inside the boat, there's a ladder in that place and the hatch above"):
    # a steel ladder from the floor up to the open roof hatch in the canopy, the sky's light through it. In full
    # colours, as every way she can use.
    x = LIFEBOAT_DOOR
    box(x - 12, 0, x + 12, 9, DARK)
    r(x - 10, 0, x + 10, 7, BLUE_LIGHT)
    r(x - 10, 0, x + 10, 2, WHITE)
    for rail in (x - 7, x + 6):
        r(rail, 9, rail + 1, FLOOR - 1, GREY)
        r(rail, 9, rail, FLOOR - 1, WHITE)
    for y in range(16, FLOOR - 4, 9):
        r(x - 6, y, x + 5, y + 1, GREY)
        r(x - 6, y, x + 5, y, WHITE)
    R.full.append((x - 13, 0, x + 13, FLOOR - 1))
    # Portholes on the sea, every 36 px, the ladder in the rhythm (the user, 2026-11-21: "Make more round
    # windows inside, space them evenly"; the boat's outside has round windows at the same columns: draw_lifeboat.py).
    for x in PORTHOLES:
        d.ellipse([x - 9, 34, x + 9, 52], fill=DARK, outline=INK)
        d.ellipse([x - 7, 36, x + 7, 50], fill=BLUE_LIGHT)
        d.chord([x - 7, 36, x + 7, 50], 10, 170, fill=BLUE)
        r(x - 5, 41, x - 2, 41, WHITE)
    # The oars in their brackets over the bench: the shaft, a red-tipped blade.
    # (Level with the boathook left of the ladder, their shafts on its rows 62 and 63: the user, 2026-11-21, "Move the oar
    # bars to be all on the same level as the bar to the left of the ladder". Generated, "proper oars there, matching the
    # current lengths": try 2 of two, a light shaft and an orange-red blade, `assets/source/ship/lifeboat-oar.png`, its
    # tries and ids in `assets/source/things/tries/README.md`; held in their brackets, drawn over them.)
    oar = Image.open(ROOT / "assets" / "source" / "ship" / "lifeboat-oar.png").convert("RGBA")
    for o in (38, 176):
        R.im.alpha_composite(oar, (88 + o, 57))
        for x in (104, 160):
            r(x + o, 59, x + o + 2, 67, DARK)
    # The bench along the side, 17 px up, harness straps hung over it.
    box(124, FLOOR - 17, width - 4, FLOOR - 13, PALE)
    box(126, FLOOR - 13, width - 6, FLOOR - 1, STEEL_SHADE)
    for x in range(132, width - 8, 28):
        r(x, FLOOR - 12, x, FLOOR - 2, GREY)
    for x in range(132, width - 20, 56):
        r(x, FLOOR - 44, x + 1, FLOOR - 18, SLATE)
        r(x + 7, FLOOR - 44, x + 8, FLOOR - 18, SLATE)
        r(x, FLOOR - 32, x + 8, FLOOR - 30, SLATE)
        r(x + 3, FLOOR - 33, x + 5, FLOOR - 29, YELLOW)
    # Its forward end, left of the ladder (the user, 2026-11-21: "Fill the inside of the boat to the left of the ladder"):
    # a bench of its own, a harness over it, a boathook in its brackets, a water can and the flare box; the second book
    # lies on it where a life jacket hung (the user: "Remove the vest from the left part of the inside. Place the book there").
    box(12, FLOOR - 17, 98, FLOOR - 13, PALE)
    box(14, FLOOR - 13, 96, FLOOR - 1, STEEL_SHADE)
    for x in range(22, 96, 28):
        r(x, FLOOR - 12, x, FLOOR - 2, GREY)
    r(72, FLOOR - 44, 73, FLOOR - 18, SLATE)
    r(79, FLOOR - 44, 80, FLOOR - 18, SLATE)
    r(72, FLOOR - 32, 80, FLOOR - 30, SLATE)
    r(75, FLOOR - 33, 77, FLOOR - 29, YELLOW)
    # (Its boathook, generated, "slightly thinner, to match the oar handles": the user's choice of three, its pole cut to
    # the oars' two rows and to the space here, its pole smoothed to one colour a row (the user), `assets/source/ship/
    # lifeboat-boathook.png`; level with the oars, in its brackets.)
    hook = Image.open(ROOT / "assets" / "source" / "ship" / "lifeboat-boathook.png").convert("RGBA")
    R.im.alpha_composite(hook, (12, 62 - SHAFT_ROW))
    for x in (30, 82):
        r(x, 59, x + 2, 67, DARK)
    box(58, FLOOR - 27, 68, FLOOR - 17, BLUE)
    r(61, FLOOR - 30, 65, FLOOR - 27, WHITE)
    box(18, FLOOR - 28, 34, FLOOR - 17, "#fb6b1d")        # (2 px further forward: the user, 2026-11-21)
    r(18, FLOOR - 24, 34, FLOOR - 22, "#ae2334")
    # Life jackets on their hooks, the ration box and the water cans on the bench.
    for x in (176, 304):
        stand(R.im, "life-jacket", x, dy=17)
    box(width - 34, FLOOR - 29, width - 16, FLOOR - 17, WHITE)
    r(width - 27, FLOOR - 26, width - 23, FLOOR - 20, RED)
    r(width - 29, FLOOR - 24, width - 21, FLOOR - 22, RED)
    for x in (204, 252):
        box(x, FLOOR - 27, x + 10, FLOOR - 17, BLUE)
        r(x + 3, FLOOR - 30, x + 7, FLOOR - 27, WHITE)
    return redecorated("lifeboat", R)        # (A, its portholes pasted back: tools/redecorate_rooms.py)


# --- Region 3's rooms (the theatre) ------------------------------------------------------------------

def dressing(width):
    """The dressing room behind the stage door, deck 6 (population: `room_dressing`): a make-up table
    under a mirror ringed with bulbs (the third book lies on it, 118, 31 px up), a stool, costumes on
    a rail, hat boxes, wig stands on a shelf, a star on the wall."""
    R = Room(width, "#f6c0a0", "#e9a58c", ceiling=CREAM, skirting=WOOD_DARK, floor="#905ea9", fleck="#6b3e75", pitch=240)
    r, box, d = R.r, R.box, R.d
    r(100, 5, 128, 8, CREAM_SHADE)
    r(104, 8, 124, 9, TUBE)
    R.door()
    # The mirror, bulbs all round it.
    box(92, 30, 146, 78, WOOD_DARK)
    box(98, 36, 140, 72, BLUE_LIGHT)
    r(100, 38, 112, 70, WHITE)
    d.line([(116, 70), (132, 38)], fill=WHITE)
    for x in range(95, 146, 8):
        for y in (33, 75):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=TUBE, outline=ORANGE)
    for y in range(41, 72, 8):
        for x in (95, 143):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=TUBE, outline=ORANGE)
    # The table under it, 30 px up: brushes in a pot, powder, a lipstick; a stool.
    box(90, FLOOR - 30, 148, FLOOR - 27, WOOD)
    for x in (92, 145):
        r(x, FLOOR - 27, x + 1, FLOOR - 1, WOOD_DARK)
    box(94, FLOOR - 26, 112, FLOOR - 16, WOOD_LIGHT)
    r(102, FLOOR - 22, 104, FLOOR - 21, WOOD_DARK)
    box(94, FLOOR - 37, 100, FLOOR - 31, PINK)
    for x, c in ((95, WOOD_DARK), (97, DARK), (99, WOOD)):
        r(x, FLOOR - 43, x, FLOOR - 37, c)
    d.ellipse([132, FLOOR - 35, 142, FLOOR - 30], fill=WHITE, outline=GREY)
    r(127, FLOOR - 36, 128, FLOOR - 31, RED)
    stand(R.im, "velvet-stool", 164)
    # Costumes on a rail, hat boxes under them, a feather boa over the rail's end.
    stand(R.im, "dress-rack", 206)
    for x, c, w in ((186, MAUVE, 16), (204, YELLOW, 14)):
        d.rounded_rectangle([x, FLOOR - 12, x + w, FLOOR - 1], radius=2, fill=c, outline=INK)
        r(x, FLOOR - 9, x + w, FLOOR - 8, WHITE)
    for k in range(7):
        d.ellipse([228 + (k % 2) * 3, FLOOR - 50 + k * 5, 233 + (k % 2) * 3, FLOOR - 45 + k * 5], fill=PINK)
    # A shelf of wig stands, and a gold star on the wall.
    r(160, 44, 196, 46, WOOD)
    r(160, 46, 196, 46, WOOD_DARK)
    for x, c in ((164, ORANGE), (176, YELLOW), (188, NAVY)):
        d.ellipse([x - 4, 30, x + 4, 40], fill=c, outline=INK)
        d.ellipse([x - 3, 34, x + 3, 42], fill=WOOD_LIGHT)
        r(x - 1, 42, x + 1, 44, WOOD_LIGHT)
    d.polygon([(214, 22), (217, 29), (224, 29), (219, 34), (221, 41), (214, 37), (207, 41), (209, 34), (204, 29), (211, 29)], fill=YELLOW, outline=ORANGE)
    R.poster(20, 34, 22, 30, [RED, YELLOW, WHITE])
    return redecorated("dressing", R)


def nook(width):
    """The reading nook behind the Library's bookcase, deck 6 (population: `room_nook`, the reward
    for bringing all ten books back): dark red walls over wood panelling, a red reading chair under
    a floor lamp, a cup on a side table, a wall of books, a rug; its way out is the gap the swung
    bookcase left. A frame hangs over the bookcase (`pic_nook`, 176, 70 px up)."""
    R = Room(width, "#7a3045", "#6e2740", ceiling=CREAM_SHADE, skirting=WOOD_DARK, floor="#9e4539", fleck="#7a3045", pitch=240)
    r, box, d = R.r, R.box, R.d
    # Panelling to waist height, a rail on it.
    r(0, FLOOR - 40, width - 1, FLOOR - 5, "#7a4528")
    r(0, FLOOR - 41, width - 1, FLOOR - 40, WOOD)
    for x in range(8, width, 24):
        r(x, FLOOR - 38, x, FLOOR - 6, "#5e3320")
    # The way out: the gap in the wall, the Library's light in it, the bookcase's back at its side.
    R.full.append((41, FLOOR - 62, 79, FLOOR - 1))
    box(41, FLOOR - 62, 77, FLOOR - 1, "#2e222f")
    r(43, FLOOR - 60, 75, FLOOR - 1, "#46291f")
    r(47, FLOOR - 56, 71, FLOOR - 1, WOOD_LIGHT)
    r(52, FLOOR - 52, 66, FLOOR - 1, CREAM)
    box(72, FLOOR - 62, 79, FLOOR - 1, WOOD_DARK)
    # A lamp, the chair, a table with a cup; a rug under them.
    r(86, FLOOR, 166, FLOOR + 2, "#f9c22b")
    for x in range(88, 166, 8):
        r(x, FLOOR, x + 3, FLOOR + 2, "#ae2334")
    stand(R.im, "floor-lamp", 100)
    chair = atlas("reading-chair")
    stand(R.im, "reading-chair", 124)
    # (She reads in it: its own pixels in full colours, the wall round it washed as the rest.)
    cx0, cy0 = 124 - chair.width // 2, FLOOR - chair.height
    R.full_px |= {(cx0 + x, cy0 + y) for x in range(chair.width) for y in range(chair.height) if chair.getpixel((x, y))[3] > 0}
    w, h = stand(R.im, "side-table", 152)
    # The spa's candle on it, in the coffee cup's place (the user, 2026-11-22); 2 px into the table's top, as on every
    # round side table.
    stand(R.im, "spa-candle", 152, dy=h - 2)
    # Books to the ceiling: a bookcase, a shelf over it, stacks on the floor.
    stand(R.im, "bookcase", 206)
    stand(R.im, "book-stack", 23)          # (left of the way out: the user, 2026-11-22; it stood against the bookcase)
    r(176, 40, 238, 42, WOOD_DARK)
    for i, x in enumerate(range(196, 236, 5)):
        c = (RED, BLUE, GREEN, YELLOW, MAUVE, TEAL, ORANGE, PINK)[i % 8]
        hh = 9 + (i * 5) % 5
        box(x, 40 - hh, x + 4, 40, c)
    # A sconce, and a picture of a black cat asleep on a red book over the stack of books (generated, try 1 of three,
    # its ear's red made black and its eyes Bumbot's yellow-green by hand: the user, 2026-11-22;
    # `assets/source/things/tries/cat-picture/`).
    cat = Image.open(ROOT / "assets" / "source" / "things" / "cat-picture.png").convert("RGBA")
    R.im.alpha_composite(cat, (23 - cat.width // 2, 38))
    box(110, 18, 118, 24, YELLOW, ORANGE)
    r(112, 24, 116, 26, TUBE)
    return redecorated("nook", R)


def lighting(width):
    """The lighting booth and the catwalk over the stage, deck 7 (population: `room_lighting`): the
    console under a window on the stage, then out through a frame onto the catwalk in the flies:
    a pipe the game's own bar of lamps hangs from (`bare_pipe`), ropes and sandbags, the hatch in the ceiling Bumbot went through, and a photo
    slot at its far end (446)."""
    R = Room(width, "#3e3546", "#2e222f", ceiling=DARK, skirting=SLATE, floor=SLATE, fleck=DARK, pitch=48)
    r, box, d = R.r, R.box, R.d
    r(96, 5, 124, 8, SLATE)
    r(100, 8, 120, 9, "#f9c22b")
    R.door()
    # The window on the stage: far below, the boards lit, the red curtains.
    box(88, 28, 200, 70, INK)
    r(90, 30, 198, 68, "#1b1828")
    r(90, 58, 198, 68, WOOD_DARK)
    r(90, 58, 198, 59, WOOD)
    r(90, 30, 100, 68, RED)
    r(188, 30, 198, 68, RED)
    d.polygon([(150, 30), (136, 58), (164, 58)], fill="#4a4460")
    d.ellipse([138, 56, 162, 62], fill=TUBE)
    r(144, 30, 144, 68, INK)
    # The console: faders, lit keys, two screens; the operator's chair.
    box(86, FLOOR - 34, 202, FLOOR - 28, GREY)
    box(90, FLOOR - 28, 198, FLOOR - 1, SLATE)
    for x in range(94, 160, 6):
        r(x, FLOOR - 33, x + 1, FLOOR - 30, INK)
        r(x - 1, FLOOR - 33 + (x * 7) % 3, x + 2, FLOOR - 32 + (x * 7) % 3, (RED, YELLOW, GREEN, BLUE_LIGHT)[(x // 6) % 4])
    for x, c in ((166, GREEN), (172, RED), (178, YELLOW), (184, BLUE)):
        r(x, FLOOR - 32, x + 3, FLOOR - 30, c)
    for x in (100, 128):
        box(x, FLOOR - 52, x + 22, FLOOR - 36, INK)
        r(x + 2, FLOOR - 50, x + 20, FLOOR - 38, TEAL)
        r(x + 4, FLOOR - 47, x + 14, FLOOR - 46, GREEN)
        r(x + 4, FLOOR - 43, x + 17, FLOOR - 42, GREEN)
        r(x + 10, FLOOR - 36, x + 12, FLOOR - 34, INK)
    stand(R.im, "office-chair", 176)
    # Out onto the catwalk: a frame, and beyond it the dark of the flies.
    r(232, 9, width - 1, FLOOR - 1, "#1b1828")
    box(228, 9, 236, FLOOR - 1, SLATE)
    r(230, 9, 233, FLOOR - 1, GREY)
    # The catwalk: a grating to walk on, a handrail on posts.
    r(236, FLOOR, width - 1, FLOOR + 3, GREY)
    for x in range(238, width, 4):
        r(x, FLOOR, x, FLOOR + 3, DARK)
    r(236, FLOOR + 4, width - 1, H - 1, "#1b1828")
    for x in range(240, width, 40):
        r(x, FLOOR + 4, x + 1, H - 1, SLATE)
    r(236, FLOOR - 34, width - 1, FLOOR - 33, GREY)
    r(236, FLOOR - 18, width - 1, FLOOR - 18, SLATE)
    for x in range(250, width, 36):
        r(x, FLOOR - 34, x + 1, FLOOR - 1, GREY)
    # A bar of lamps overhead, their beams falling to the stage.
    r(244, 16, width - 12, 17, GREY)
    for x, c in ((262, YELLOW), (300, PINK), (338, BLUE_LIGHT)):
        r(x + 3, 17, x + 4, 22, GREY)
        box(x, 22, x + 9, 31, INK)
        r(x + 2, 31, x + 7, 32, c)
        d.polygon([(x + 2, 33), (x + 7, 33), (x + 16, FLOOR - 35), (x - 7, FLOOR - 35)], fill="#2c2840")
    # Ropes and sandbags.
    for x, y in ((372, 70), (384, 54)):
        r(x, 9, x, y, WOOD)
        d.rounded_rectangle([x - 4, y, x + 4, y + 12], radius=3, fill=WOOD_LIGHT, outline=INK)
    # The hatch in the ceiling he went through: open, its lid hanging, a rope up into it.
    box(404, 8, 430, 14, INK)
    r(406, 9, 428, 13, "#0d0b14")
    r(430, 9, 432, 30, SLATE)
    r(416, 13, 416, 46, WOOD)
    d.ellipse([413, 46, 419, 54], outline=WOOD)
    return rail_end(bare_pipe(redecorated("lighting", R)))


# The three lamps painted over the catwalk, with their light, are the game's own since 2026-12-14, on a bar that comes down
# (tools/build_lamp_bar.py): under their pipe the wall is bare, taken there and back from the clear stretch over the railing's end.
def bare_pipe(im):
    im = im.copy()
    px, src = im.load(), im.copy().load()
    a, b = 434, 466
    for x in range(250, 362):
        k = (x - 250) % (2 * (b - a))
        sx = a + k if k < b - a else 2 * b - a - 1 - k
        for y in range(19, RAIL_TOP):
            px[x, y] = src[sx, y]
    return im


# The catwalk's railing ends at a post at the catwalk's far end, and on its handrail just before that post the words are
# scratched (the user, 2026-12-02: the photo slot's frame there replaced by "ФСБ ПАСУТ СУКИ!" "engraved on the far end
# of the railing"; "if the railing ends on the close up ..., it should also end in the game, where the scratch is").
# Done on the redrawn picture, in its own colours: the last baluster (466) taken out, so the scratch has a clear stretch;
# the end post (473 to 477) with its cap; nothing past it; the scratch a dashed groove along the handrail's middle row.
# E at it shows the close-up (assets/source/closeups/engraving/). RAIL_SCRATCH is the box the game pulses
# (`IN_ROOM.sec_engraving` in src/highlight.js).
RAIL_TOP, RAIL_MID_ROW, RAIL_FOOT = 93, 109, 126
RAIL_SCRATCH = (446, 90, 480, 97)


def rail_end(im):
    im = im.copy()
    px = im.load()
    for x in (466, 467, 468):                     # the last baluster and its shadow: as 6 px forward of it
        for y in range(RAIL_TOP, RAIL_FOOT + 1):
            px[x, y] = px[x - 6, y]
    for x in (478, 479):                          # past the post: the wall, as just over the rail
        for y in range(RAIL_TOP - 3, RAIL_FOOT + 1):
            px[x, y] = px[x, RAIL_TOP - 4 - (y % 2)]
    post = [(142, 154, 156, 255), (131, 143, 148, 255), (122, 131, 137, 255), (105, 114, 123, 255), (83, 83, 98, 255)]
    for i, c in enumerate(post):
        for y in range(RAIL_TOP - 1, RAIL_FOOT + 1):
            px[473 + i, y] = c
    for x in range(472, 479):                     # its cap
        px[x, RAIL_TOP - 3] = (175, 187, 180, 255)
        px[x, RAIL_TOP - 2] = (122, 131, 137, 255)
    for x in (449, 450, 452, 453, 454, 457, 458, 460, 461, 463, 465, 466, 468, 469):
        px[x, RAIL_TOP + 1] = (52, 50, 64, 255)   # the scratch
    im.save(OUT / "lighting.png")
    return im


# --- Region 4's rooms (deck 9's cabins) --------------------------------------------------------------
# Passenger cabins in cabin 8206's colours (tools/draw_cabin.py): cream panels under a wood cornice,
# grey carpet, wood furniture, teal runners.

CAB_WALL, CAB_SEAM = "#ece3cf", "#ddd2bb"
CAB_WOOD, CAB_WOOD_DARK, CAB_WOOD_LIGHT = "#cd683d", "#9e4539", "#e6904e"
CAB_TEAL, CAB_TEAL_LIGHT = "#0b5e65", "#0b8a8f"
BED_UP = 32                 # a made bed's top over the floor


def cabin_room(width, lights):
    R = Room(width, CAB_WALL, CAB_SEAM, ceiling="#f6f3ec", skirting=GREY, floor="#9babb2", fleck="#7f708a", pitch=48)
    R.r(0, 6, width - 1, 7, CAB_WOOD)
    R.r(0, 8, width - 1, 8, CAB_WOOD_DARK)
    R.r(0, FLOOR - 4, width - 1, FLOOR - 4, SLATE)
    for x in lights:
        R.r(x - 3, 5, x + 3, 5, TUBE)
    R.keep = (CAB_WALL, CAB_SEAM, "#f6f3ec")
    R.washed = True
    return R


def cabin_door(R, x):
    """A cabin door's inside face: wood, a lever, the escape plan."""
    r, x0, top = R.r, x - 14, FLOOR - 80
    R.full.append((x0, top, x0 + 28, FLOOR - 5))
    r(x0, top, x0 + 28, FLOOR - 5, CAB_WOOD_DARK)
    r(x0 + 2, top + 2, x0 + 26, FLOOR - 5, CAB_WOOD)
    r(x0 + 3, top + 3, x0 + 3, FLOOR - 6, CAB_WOOD_LIGHT)
    r(x0 + 8, top + 12, x0 + 20, top + 28, WHITE)
    r(x0 + 9, top + 14, x0 + 19, top + 14, GREEN)
    R.d.line([(x0 + 10, top + 18), (x0 + 18, top + 24)], fill=GREEN)
    r(x0 + 21, top + 40, x0 + 25, top + 41, GREY)


def bed(R, x0, x1, head=1, made=True, runner=CAB_TEAL):
    """A bed side on, its headboard at the `head` end (1: aft, right): the base, the mattress, the
    duvet falling toward the floor, pillows, a runner across its foot. Unmade: the bare mattress."""
    r, d, box = R.r, R.d, R.box
    hx = x1 if head > 0 else x0
    box(min(hx, hx - head * 6), FLOOR - 50, max(hx, hx - head * 6), FLOOR - 1, CAB_WOOD, CAB_WOOD_DARK)
    a, b = (x0, x1 - 7) if head > 0 else (x0 + 7, x1)
    box(a, FLOOR - 12, b, FLOOR - 1, CAB_WOOD_DARK, INK)
    if made:
        d.rounded_rectangle([a - 1, FLOOR - BED_UP, b, FLOOR - 4], radius=3, fill=WHITE, outline=GREY)
        r(a, FLOOR - 24, b - 1, FLOOR - 24, PALE)
        fx = a + 8 if head > 0 else b - 22
        r(fx, FLOOR - BED_UP, fx + 14, FLOOR - 5, runner)
        for y in range(FLOOR - BED_UP + 3, FLOOR - 7, 5):
            d.line([(fx + 2, y + 2), (fx + 7, y), (fx + 12, y + 2)], fill=CAB_TEAL_LIGHT)
        px = b - 22 if head > 0 else a + 4
        d.rounded_rectangle([px, FLOOR - BED_UP - 7, px + 18, FLOOR - BED_UP], radius=3, fill=WHITE, outline=GREY)
    else:
        box(a, FLOOR - 26, b, FLOOR - 12, "#f2f6f6", GREY)
        for x in range(a + 4, b - 2, 6):
            r(x, FLOOR - 25, x, FLOOR - 13, BLUE_LIGHT)
        r(a + 1, FLOOR - 19, b - 1, FLOOR - 19, PALE)


def wall_lamp(R, x, y):
    R.r(x - 4, y, x + 4, y + 6, YELLOW)
    R.r(x - 3, y + 7, x + 3, y + 7, ORANGE)
    R.r(x - 1, y + 8, x + 1, y + 11, CAB_WOOD_DARK)


def picture(R, x, y, w, h, colours):
    R.box(x, y, x + w, y + h, CAB_WOOD_LIGHT, CAB_WOOD_DARK)
    R.r(x + 2, y + 2, x + w - 2, y + h - 2, colours[0])
    R.r(x + 2, y + h // 2, x + w - 2, y + h - 2, colours[1])
    R.d.ellipse([x + w - 9, y + 4, x + w - 5, y + 8], fill=colours[2])


def desk(R, x0, x1, up=26):
    """A wood desk with a drawer, and a stool pushed under it."""
    r, box = R.r, R.box
    box(x0, FLOOR - up, x1, FLOOR - up + 3, CAB_WOOD, CAB_WOOD_DARK)
    box(x0 + 2, FLOOR - up + 3, x0 + 18, FLOOR - 1, CAB_WOOD, CAB_WOOD_DARK)
    r(x0 + 8, FLOOR - up + 8, x0 + 12, FLOOR - up + 9, CAB_WOOD_LIGHT)
    r(x1 - 2, FLOOR - up + 3, x1 - 1, FLOOR - 1, CAB_WOOD_DARK)
    box(x0 + 24, FLOOR - 14, x1 - 6, FLOOR - 11, CAB_TEAL, INK)
    for x in (x0 + 26, x1 - 9):
        r(x, FLOOR - 11, x + 1, FLOOR - 1, CAB_WOOD_DARK)


def wardrobe(R, x0, x1, open_=False):
    r, box = R.r, R.box
    box(x0, FLOOR - 92, x1, FLOOR - 5, CAB_WOOD, CAB_WOOD_DARK)
    mid = (x0 + x1) // 2
    if open_:
        r(x0 + 2, FLOOR - 90, x1 - 2, FLOOR - 7, "#45293f")
        r(x0 + 2, FLOOR - 82, x1 - 2, FLOOR - 81, GREY)
        for x, c in ((x0 + 5, WHITE), (x0 + 10, BLUE_LIGHT), (x0 + 15, WHITE)):
            r(x, FLOOR - 80, x + 3, FLOOR - 52, c)
            r(x + 1, FLOOR - 84, x + 1, FLOOR - 81, GREY)
        box(x0 + 4, FLOOR - 22, x1 - 4, FLOOR - 8, ORANGE, INK)           # the life jackets' box
    else:
        r(mid, FLOOR - 90, mid, FLOOR - 7, CAB_WOOD_DARK)
        r(x0 + 3, FLOOR - 88, mid - 3, FLOOR - 9, "#d9e6e2")
        R.d.line([(x0 + 5, FLOOR - 60), (mid - 6, FLOOR - 84)], fill=WHITE)
        r(mid + 3, FLOOR - 50, mid + 4, FLOOR - 42, GREY)


def cleanup(width):
    """The cabin mid-cleanup, deck 9 (population: `room_cleanup`), an inside cabin with its door held
    open: the bed stripped to its mattress, the sheets in a heap, the pillows piled on the chair, the
    wardrobe open, the housekeeping trolley in the middle of the room, a spray bottle and a bucket.
    (A chest of drawers left of the door, her clock on it, and the painting are laid over this: tools/redecorate_rooms.py
    `laid`, the user's, 2026-12-13; the robot vacuum's dock stood there.) (The bedmaker who shook out a sheet at the bed's foot works on
    deck 10 since, in the doorway of a cabin with nothing behind it since 2026-12-12: 10F, src/world/bedsheet.js.)"""
    R = cabin_room(width, (60, 130, 200))
    r, box, d = R.r, R.box, R.d
    cabin_door(R, DOOR_X)
    wardrobe(R, 80, 108, open_=True)
    picture(R, 122, 36, 30, 22, (BLUE_LIGHT, BLUE, WHITE))
    stand(R.im, "towel-trolley", 132)
    # A bucket and a spray bottle.
    box(150, FLOOR - 11, 159, FLOOR - 1, BLUE, INK)
    r(151, FLOOR - 13, 158, FLOOR - 12, GREY)
    r(163, FLOOR - 9, 166, FLOOR - 1, PINK)
    r(163, FLOOR - 12, 167, FLOOR - 10, WHITE)
    # The stripped bed, the old sheets heaped at its foot on the floor; the wall lamp over its head.
    bed(R, 186, 236, made=False)
    d.rounded_rectangle([176, FLOOR - 9, 198, FLOOR], radius=4, fill=WHITE, outline=GREY)
    d.rounded_rectangle([170, FLOOR - 5, 186, FLOOR], radius=3, fill="#f2f6f6", outline=GREY)
    d.line([(180, FLOOR - 6), (192, FLOOR - 4)], fill=PALE)
    for k in range(3):                                                    # the pillows, piled on the bed's head
        d.rounded_rectangle([210 - k, FLOOR - 33 - k * 6, 228 - k, FLOOR - 27 - k * 6], radius=3, fill=WHITE, outline=GREY)
    wall_lamp(R, 222, FLOOR - 70)
    return redecorated("cleanup", R)


def balcabin9(width):
    """The balcony cabin, deck 9 (population: `room_balcabin_9`): a mirrored wardrobe, the desk with
    the fruit basket (its tangerine at 150, 30 px up), the bed with a towel swan on it, and the glass
    door onto the balcony (262): sea and sky in it, the curtains drawn back."""
    R = cabin_room(width, (60, 150, 230))
    r, box, d = R.r, R.box, R.d
    cabin_door(R, DOOR_X)
    wardrobe(R, 82, 110)
    # The desk under a mirror, the fruit basket on it (the tangerine lies in the basket).
    box(128, 34, 172, 66, CAB_WOOD_LIGHT, CAB_WOOD_DARK)
    r(131, 37, 169, 63, "#d9e6e2")
    d.line([(134, 60), (150, 40)], fill=WHITE)
    desk(R, 126, 176)
    box(142, FLOOR - 31, 158, FLOOR - 26, WOOD, INK)
    for x in range(144, 158, 3):
        r(x, FLOOR - 30, x, FLOOR - 27, WOOD_DARK)
    d.ellipse([139, FLOOR - 33, 144, FLOOR - 28], fill=GREEN, outline=INK)
    d.ellipse([155, FLOOR - 34, 161, FLOOR - 28], fill=RED, outline=INK)
    r(164, FLOOR - 36, 166, FLOOR - 27, CAB_TEAL)                          # a bottle of water
    r(164, FLOOR - 38, 166, FLOOR - 37, WHITE)
    # The bed, its head forward so the pillows are away from the glass; a towel swan on the duvet.
    bed(R, 184, 236, head=-1)
    stand(R.im, "towel-swan", 220, dy=BED_UP)
    wall_lamp(R, 194, FLOOR - 70)
    picture(R, 204, 34, 26, 20, (YELLOW, ORANGE, WHITE))
    # The balcony door: floor-to-ceiling glass in a white frame, sky, sea, the rail outside.
    R.full.append((236, FLOOR - 91, R.w - 1, FLOOR - 1))       # the way out onto the balcony
    box(240, FLOOR - 86, 284, FLOOR - 1, WHITE, GREY)
    r(243, FLOOR - 83, 281, FLOOR - 2, BLUE_LIGHT)
    r(243, FLOOR - 40, 281, FLOOR - 2, BLUE)
    r(243, FLOOR - 41, 281, FLOOR - 41, WHITE)
    for x, y in ((250, FLOOR - 30), (266, FLOOR - 22), (274, FLOOR - 33)):
        r(x, y, x + 5, y, BLUE_LIGHT)
    d.ellipse([248, FLOOR - 76, 262, FLOOR - 70], fill=WHITE)
    d.ellipse([256, FLOOR - 79, 272, FLOOR - 71], fill=WHITE)
    r(243, FLOOR - 34, 281, FLOOR - 33, WHITE)                             # the balcony's rail
    for x in range(246, 282, 9):
        r(x, FLOOR - 33, x, FLOOR - 2, WHITE)
    r(261, FLOOR - 83, 262, FLOOR - 2, WHITE)
    r(258, FLOOR - 46, 259, FLOOR - 38, GREY)                              # the handle
    r(236, FLOOR - 90, 286, FLOOR - 88, GREY)                              # the curtain rail
    for x0 in (236, 281):
        box(x0, FLOOR - 88, x0 + 6, FLOOR - 3, "#7f708a", SLATE)
        r(x0 + 3, FLOOR - 86, x0 + 3, FLOOR - 5, SLATE)
    return redecorated("balcabin9", R)


def balcony_door(R, ajar, curtain="#7f708a"):
    """The glass door onto the balcony (262), floor to ceiling in a white frame: sky, sea, the rail
    outside; the curtains drawn back. Ajar: its leaf slid aside, the forward curtain blowing in."""
    r, box, d = R.r, R.box, R.d
    R.full.append((236, FLOOR - 91, R.w - 1, FLOOR - 1))       # the way out onto the balcony
    box(240, FLOOR - 86, 284, FLOOR - 1, WHITE, GREY)
    r(243, FLOOR - 83, 281, FLOOR - 2, BLUE_LIGHT)
    r(243, FLOOR - 40, 281, FLOOR - 2, BLUE)
    r(243, FLOOR - 41, 281, FLOOR - 41, WHITE)
    for x, y in ((250, FLOOR - 30), (266, FLOOR - 22), (274, FLOOR - 33)):
        r(x, y, x + 5, y, BLUE_LIGHT)
    d.ellipse([248, FLOOR - 76, 262, FLOOR - 70], fill=WHITE)
    d.ellipse([256, FLOOR - 79, 272, FLOOR - 71], fill=WHITE)
    r(243, FLOOR - 34, 281, FLOOR - 33, WHITE)                             # the balcony's rail
    for x in range(246, 282, 9):
        r(x, FLOOR - 33, x, FLOOR - 2, WHITE)
    if ajar:
        # The leaf slid aft over the fixed pane: a doubled frame there, the opening clear.
        r(262, FLOOR - 83, 263, FLOOR - 2, WHITE)
        r(272, FLOOR - 83, 273, FLOOR - 2, WHITE)
        r(264, FLOOR - 83, 271, FLOOR - 2, "#c7e4ef")
        r(269, FLOOR - 46, 270, FLOOR - 38, GREY)
    else:
        r(261, FLOOR - 83, 262, FLOOR - 2, WHITE)
        r(258, FLOOR - 46, 259, FLOOR - 38, GREY)                          # the handle
    r(236, FLOOR - 90, 286, FLOOR - 88, GREY)                              # the curtain rail
    box(281, FLOOR - 88, 287, FLOOR - 3, curtain, SLATE)
    r(284, FLOOR - 86, 284, FLOOR - 5, SLATE)
    if ajar:
        d.polygon([(236, FLOOR - 88), (242, FLOOR - 88), (251, FLOOR - 30), (247, FLOOR - 8), (240, FLOOR - 14)], fill=curtain, outline=SLATE)
        d.line([(239, FLOOR - 86), (246, FLOOR - 16)], fill=SLATE)
    else:
        box(236, FLOOR - 88, 242, FLOOR - 3, curtain, SLATE)
        r(239, FLOOR - 86, 239, FLOOR - 5, SLATE)


def suitcase(R, x, colour, open_=False):
    r, box = R.r, R.box
    box(x, FLOOR - 16, x + 22, FLOOR - 1, colour, INK)
    r(x + 2, FLOOR - 9, x + 20, FLOOR - 8, INK)
    r(x + 9, FLOOR - 19, x + 13, FLOOR - 17, INK)
    if open_:
        box(x, FLOOR - 30, x + 22, FLOOR - 17, colour, INK)
        r(x + 3, FLOOR - 20, x + 8, FLOOR - 17, WHITE)
        r(x + 10, FLOOR - 21, x + 18, FLOOR - 17, PINK)


def balcabin8m(width):
    """Deck 8 midships' balcony cabin, being aired (population: `room_balcabin_8m`): the bed
    stripped, the fresh linen piled on it, a steward's trolley of towels, the wardrobe open, the
    balcony door slid aside and its curtain blowing in."""
    R = cabin_room(width, (60, 150, 230))
    cabin_door(R, DOOR_X)
    wardrobe(R, 82, 110, open_=True)
    desk(R, 126, 176)

    stand(R.im, "towel-trolley", 160)
    bed(R, 184, 236, head=-1, made=False)
    for k in range(3):                                                    # the fresh linen, folded
        R.box(206, FLOOR - 32 - k * 5, 228, FLOOR - 27 - k * 5, WHITE, GREY)
    wall_lamp(R, 194, FLOOR - 70)
    picture(R, 204, 34, 26, 20, (BLUE_LIGHT, BLUE, WHITE))
    balcony_door(R, True, "#4d9be6")
    return redecorated("balcabin8m", R)


def balcabin8a(width):
    """Deck 8 aft's: honeymoon-tidy: a red runner, two suitcases by the wardrobe, flowers on the desk."""
    R = cabin_room(width, (60, 150, 230))
    cabin_door(R, DOOR_X)
    wardrobe(R, 82, 110)
    suitcase(R, 112, RED)
    desk(R, 138, 180)
    stand(R.im, "rose-glass", 152, dy=26)
    bed(R, 186, 236, head=-1, runner=RED)
    wall_lamp(R, 196, FLOOR - 70)
    picture(R, 206, 34, 26, 20, (PINK, MAUVE, YELLOW))
    balcony_door(R, True, "#ae2334")
    return redecorated("balcabin8a", R)


def balcabin9a(width):
    """Deck 9 aft's: a family's: the wardrobe open, a beach bag and a swim ring on the bed, a
    bucket and spade on the floor."""
    R = cabin_room(width, (60, 150, 230))
    cabin_door(R, DOOR_X)
    wardrobe(R, 82, 110, open_=True)
    desk(R, 126, 176)
    stand(R.im, "bucket-spade", 118)
    stand(R.im, "orange-juice", 150, dy=26)
    bed(R, 184, 236, head=-1, runner=ORANGE)
    stand(R.im, "beach-bag", 222, dy=BED_UP)
    stand(R.im, "swim-ring", 204, dy=BED_UP)
    wall_lamp(R, 194, FLOOR - 70)
    picture(R, 132, 36, 30, 20, (YELLOW, GREEN, WHITE))
    balcony_door(R, True, "#1ebc73")
    return redecorated("balcabin9a", R)


def balcabin10a(width):
    """Deck 10 aft's: a celebration: champagne in its bucket by the desk, glasses and a cake slice
    on it, a mauve runner."""
    R = cabin_room(width, (60, 150, 230))
    cabin_door(R, DOOR_X)
    wardrobe(R, 82, 110)
    desk(R, 126, 176)
    stand(R.im, "wine-glasses", 146, dy=26)
    stand(R.im, "cake-slice", 164, dy=26)
    stand(R.im, "champagne-bucket", 116)
    bed(R, 184, 236, head=-1, runner=MAUVE)
    wall_lamp(R, 194, FLOOR - 70)
    picture(R, 204, 34, 26, 20, (NAVY, BLUE, YELLOW))
    balcony_door(R, True, "#905ea9")
    return redecorated("balcabin10a", R)


def guest10(width):
    """The balcony guest's cabin, deck 10 aft (population: `room_guest_10`): a man travelling
    alone: an open suitcase, his slippers, the reading lamp on, his hat on the bed; the balcony
    door shut (it locked behind him)."""
    R = cabin_room(width, (60, 150, 230))
    r = R.r
    cabin_door(R, DOOR_X)
    wardrobe(R, 82, 110)
    suitcase(R, 114, GREEN, open_=True)
    desk(R, 142, 180)
    stand(R.im, "table-lamp", 152, dy=26)
    R.box(162, FLOOR - 29, 174, FLOOR - 26, CREAM, INK)                    # a crossword, his pen
    r(164, FLOOR - 30, 170, FLOOR - 30, RED)
    bed(R, 186, 236, head=-1, runner=GREEN)
    R.d.ellipse([210, FLOOR - 38, 228, FLOOR - 32], fill=CREAM, outline=INK)   # his panama
    R.box(214, FLOOR - 42, 224, FLOOR - 35, CREAM, INK)
    r(214, FLOOR - 37, 224, FLOOR - 36, NAVY)
    for x in (190, 197):                                                  # slippers
        R.box(x, FLOOR - 4, x + 5, FLOOR - 1, NAVY, INK)
    wall_lamp(R, 196, FLOOR - 70)
    picture(R, 206, 34, 26, 20, (BLUE_LIGHT, GREEN, WHITE))
    balcony_door(R, False, "#0b5e65")
    return guest_door(redecorated("guest10", R))


def guest_door(im):
    """His balcony door made again (10BG, the user, 2026-12-14: "there's no door, just windows"): the redraw's white door with a
    window in it (assets/source/ship/redeco/guest10-door/) in a picture of its own over the room's, `guest10-front.png`, which the
    game takes off once she has let him in; under it, in the room's own picture, the doorway open: the balcony's rail and the live
    view, the leaf swung in, edge on at its hinges."""
    redraw = Image.open(ROOT / "assets/source/ship/redeco/guest10-door/out-1.png").convert("RGBA")
    front = Image.new("RGBA", im.size)
    front.paste(redraw.crop((83, 25, 122, 112)), (243, 41))
    front.paste((0, 0, 0, 0), (251, 47, 274, 89))
    front.save(OUT / "guest10-front.png")
    rail = im.getpixel((246, 110))
    im.paste((0, 0, 0, 0), (243, 45, 275, 127))
    im.paste(rail, (243, 94, 275, 96))
    for x in range(246, 275, 9):
        im.paste(rail, (x, 96, x + 1, 127))
    edge, face = front.getpixel((280, 60)), front.getpixel((248, 100))
    im.paste(face, (275, 44, 281, 127))
    im.paste(edge, (275, 44, 276, 127))
    im.paste(edge, (280, 44, 281, 127))
    im.paste(redraw.getpixel((86, 75)), (273, 89, 276, 95))
    im.save(OUT / "guest10.png")
    return im


def atlas_names():
    return json.loads((ROOT / "assets" / "ship" / "ship.json").read_text(encoding="utf-8"))["frames"]


def adjoin(width):
    """Two adjoining inside cabins, deck 9 (population: `room_adjoin`): a family's. The parents' (in
    at 59): a made bed, a desk, suitcases. The connecting door in the wall between them stands open
    (216). The children's (out at 373): two beds end to end and, across the way through, a blanket
    fort (232-300, crawl): sheets pegged over two chairs, a torch glowing inside, a teddy on guard."""
    R = cabin_room(width, (60, 150, 280, 372))
    r, box, d = R.r, R.box, R.d
    cabin_door(R, DOOR_X)
    cabin_door(R, width - DOOR_X)
    # The parents' cabin.
    wardrobe(R, 82, 108)
    stand(R.im, "luggage-rack", 128)
    stand(R.im, "suitcases", 128, dy=20)
    picture(R, 118, 34, 26, 20, (BLUE_LIGHT, GREEN, WHITE))
    bed(R, 150, 204, runner=RED)
    wall_lamp(R, 192, FLOOR - 70)
    # The wall between the cabins, seen end on, its doorway open; the door's leaf swung back flat
    # against the children's wall.
    box(213, 9, 219, FLOOR - 80, CAB_WALL, CAB_SEAM)
    r(213, FLOOR - 81, 219, FLOOR - 80, CAB_WOOD_DARK)
    box(220, FLOOR - 79, 228, FLOOR - 5, CAB_WOOD, CAB_WOOD_DARK)
    r(226, FLOOR - 42, 227, FLOOR - 36, GREY)
    # The children's cabin: drawings taped to the wall, a bed, toys.
    for x, y, c in ((246, 30, PINK), (262, 36, YELLOW), (278, 28, BLUE_LIGHT)):
        box(x, y, x + 12, y + 14, WHITE, GREY)
        d.ellipse([x + 3, y + 3, x + 9, y + 9], fill=c)
        r(x + 5, y - 1, x + 7, y, RED)
    wall_lamp(R, 326, FLOOR - 70)
    bed(R, 306, 346, head=-1, runner=ORANGE)
    d.ellipse([350, FLOOR - 9, 358, FLOOR - 1], fill=RED, outline=INK)     # a ball
    r(351, FLOOR - 6, 357, FLOOR - 5, WHITE)
    box(392, FLOOR - 26, 414, FLOOR - 1, CAB_WOOD, CAB_WOOD_DARK)          # a toy chest
    r(393, FLOOR - 18, 413, FLOOR - 18, CAB_WOOD_DARK)
    d.ellipse([398, FLOOR - 34, 408, FLOOR - 26], fill=YELLOW, outline=INK)  # a rubber duck on it
    r(407, FLOOR - 31, 410, FLOOR - 30, ORANGE)
    # (The blanket fort across the way through is a picture of its own, in front of her: `fort()`.)
    fort()
    return redecorated("adjoin", R)


# --- Region 6's room (deck 11) ---------------------------------------------------------------------
def restroom(width):
    """The restrooms by the Chapel, deck 12 (the user, 2026-11-24: "entreable to a small restroom cabin, not too wide",
    between the checkpoint's crew door and the glass doors; 124 px, its door 70 in): tiles to waist height, at the forward
    wall a tall mirror where she fixes her hair (`mirror`, as in her crew cabin), a washbasin in a stone counter with a
    small plant and a print over it, a hand dryer on the wall (nothing to do with it, the user, 2026-12-05), a bin; aft of the door a
    stall, shut, its lock red (someone hums in it: the soundscape's `PLACES`)."""
    TILE, GROUT, PAINT = "#f4f4ee", "#c7cfcc", "#dfe6e2"
    R = Room(width, PAINT, "#cdd6d2", ceiling=WHITE, skirting=GREY, floor="#9babb2", fleck=SLATE, pitch=240)
    r, box, d = R.r, R.box, R.d
    R.tube(30, 28)
    R.tube(92, 22)
    # Tiles to waist height, a band of blue ones along their top.
    r(0, FLOOR - 46, width - 1, FLOOR - 5, TILE)
    for y in range(FLOOR - 46, FLOOR - 4, 7):
        r(0, y, width - 1, y, GROUT)
    for x in range(3, width, 7):
        r(x, FLOOR - 46, x, FLOOR - 5, GROUT)
    r(0, FLOOR - 48, width - 1, FLOOR - 46, BLUE)
    # The end walls.
    for x0, x1 in ((0, 2), (width - 3, width - 1)):
        r(x0, 9, x1, FLOOR - 1, "#b8c3bf")
    # The mirror at the forward wall, turned to the room (her crew cabin's, hung on the wall): chrome frame, glass.
    top, foot = 54, FLOOR - 22                # (18 px lower than at first, at her face: the user, 2026-11-25)
    d.polygon([(6, top), (20, top + 2), (20, foot - 2), (6, foot)], fill=GREY, outline=SLATE)
    d.polygon([(8, top + 3), (18, top + 4), (18, foot - 4), (8, foot - 3)], fill="#bfe3f2")
    d.line([(10, top + 26), (15, top + 10)], fill=WHITE)
    d.line([(10, top + 38), (14, top + 28)], fill=WHITE)
    R.full.append((5, top - 1, 21, foot + 1))
    # (The look laid over this keeps its own mirror, moved down by tools/redecorate_rooms.py to the same place.)
    # The washbasin in its stone counter, a cabinet under it; the tap, the soap; a small plant; a print over it.
    box(24, FLOOR - 32, 47, FLOOR - 28, "#e6e1d6", SLATE)
    d.ellipse([29, FLOOR - 33, 41, FLOOR - 29], fill=WHITE, outline=GREY)
    r(34, FLOOR - 38, 35, FLOOR - 33, GREY)
    r(34, FLOOR - 38, 38, FLOOR - 37, GREY)
    box(25, FLOOR - 27, 46, FLOOR - 2, "#d9cfc0", SLATE)
    r(35, FLOOR - 26, 35, FLOOR - 3, SLATE)
    r(32, FLOOR - 16, 33, FLOOR - 13, GREY)
    r(37, FLOOR - 16, 38, FLOOR - 13, GREY)
    box(42, FLOOR - 44, 45, FLOOR - 38, WHITE, GREY)
    box(25, FLOOR - 37, 28, FLOOR - 33, "#cd683d", WOOD_DARK)
    for x, y in ((24, FLOOR - 40), (26, FLOOR - 42), (28, FLOOR - 40), (27, FLOOR - 39), (25, FLOOR - 38)):
        r(x, y, x + 1, y + 1, GREEN)
    box(28, 48, 40, 62, WHITE, SLATE)
    r(30, 50, 38, 60, "#8fd3ff")
    r(30, 56, 38, 60, "#4d9be6")
    r(33, 52, 35, 53, WHITE)
    # The hand dryer on the wall, its nozzle down; a bin under it.
    box(44, FLOOR - 64, 54, FLOOR - 52, WHITE, SLATE)
    r(46, FLOOR - 61, 52, FLOOR - 60, PALE)
    box(47, FLOOR - 52, 51, FLOOR - 49, GREY, SLATE)
    # (Washed with the room since 2026-12-05: nothing E does to it, the user's "not interactable, as we planned".)
    box(48, FLOOR - 11, 54, FLOOR - 1, GREY, SLATE)
    r(48, FLOOR - 11, 54, FLOOR - 10, SLATE)
    # Its door (the corridor's own, from inside).
    R.door(70, frame="door-restroom")
    # The stall aft of the door: a laminate partition on steel feet, its door shut, its lock showing red.
    box(87, FLOOR - 72, 120, FLOOR - 6, "#c9b8a6", SLATE)
    r(87, FLOOR - 73, 120, FLOOR - 72, GREY)
    box(91, FLOOR - 69, 116, FLOOR - 7, "#d8c7b4", SLATE)
    for x in (88, 118):
        r(x, FLOOR - 6, x + 1, FLOOR - 1, GREY)
    box(110, FLOOR - 40, 113, FLOOR - 37, RED, INK)
    r(93, FLOOR - 44, 94, FLOOR - 40, GREY)
    # Redecorated (the user's choice of 2026-11-24, C: modern, pale grey stone, brushed steel): tools/redecorate_rooms.py.
    return redecorated("restroom", R)


def coldroom(width):
    """The Garden Cafe's cold room (`room_coldroom`): insulated panels with frost along their seams,
    the cooler's unit on the ceiling with icicles under it, shelves of tubs and boxes, and on the low
    shelf in the middle the place of the ice cream mix's canister (the game draws it, at 150)."""
    ICE, ICE_SEAM, FROST = "#cfeaf5", "#8fd3ff", "#ffffff"
    R = Room(width, ICE, ICE_SEAM, ceiling=PALE, skirting=GREY, floor=SLATE, fleck=DARK, pitch=40)
    R.keep = [ICE]
    R.tube(70, 30)
    R.tube(180, 30)
    # Frost: creeping down from the ceiling and up from the floor along the panels' seams.
    for x in range(0, width, 40):
        for k, h in enumerate((9, 6, 4, 2)):
            R.r(x - k, 9, x + k, 9 + h, FROST)
            R.r(x - k, FLOOR - 5 - h + 1, x + k, FLOOR - 5, FROST)
    for x in range(6, width, 9):
        R.r(x, 9, x + 1, 9 + (x * 7) % 4, FROST)
    R.door()
    # The cooler: a grey unit under the ceiling, its two fans, icicles along its lip.
    R.box(104, 9, 168, 26, GREY)
    R.r(105, 10, 167, 12, PALE)
    for cx in (120, 152):
        R.d.ellipse([cx - 7, 13, cx + 7, 25], fill=DARK, outline=INK)
        R.r(cx - 5, 18, cx + 5, 19, GREY)
        R.r(cx - 1, 14, cx, 24, GREY)
    for i, x in enumerate(range(106, 168, 5)):
        R.r(x, 27, x + 1, 28 + (i * 5) % 6, FROST)
    # A thermometer by the door: well under zero.
    R.box(84, 44, 90, 66, WHITE)
    R.r(86, 58, 88, 64, BLUE)
    R.r(87, 47, 87, 58, GREY)
    # Shelves: tubs of ice cream in three flavours, boxes of cones; the canister's low shelf.
    R.shelves(96, 130, [FLOOR - 92, FLOOR - 62], post=SLATE, board=GREY)
    for i, x in enumerate(range(99, 126, 11)):
        R.box(x, FLOOR - 92 - 12, x + 10, FLOOR - 92, [PINK, CREAM, "#7a4528"][i % 3])
        R.r(x, FLOOR - 92 - 12, x + 10, FLOOR - 92 - 10, WHITE)
        R.box(x, FLOOR - 62 - 12, x + 10, FLOOR - 62, [CREAM, "#7a4528", PINK][i % 3])
        R.r(x, FLOOR - 62 - 12, x + 10, FLOOR - 62 - 10, WHITE)
    R.shelves(136, 164, [FLOOR - 30], post=SLATE, board=GREY)
    R.r(136, FLOOR - 30, 165, FLOOR - 28, GREY)
    R.shelves(176, 230, [FLOOR - 96, FLOOR - 66, FLOOR - 36], post=SLATE, board=GREY)
    R.boxes(180, 228, FLOOR - 96, [CREAM, ORANGE, CREAM])
    R.boxes(180, 228, FLOOR - 66, [BLUE_LIGHT, CREAM, PINK])
    for i, x in enumerate(range(180, 222, 15)):
        R.box(x, FLOOR - 36 - 14, x + 12, FLOOR - 36, [WHITE, BLUE_LIGHT, WHITE][i % 3])
        R.r(x + 2, FLOOR - 36 - 10, x + 10, FLOOR - 36 - 9, BLUE)
    # On the floor: a crate of ice, a stack of cone boxes; hooks with a quilted jacket by the door.
    R.box(182, FLOOR - 20, 212, FLOOR - 1, BLUE_LIGHT)
    for x in range(185, 210, 6):
        R.r(x, FLOOR - 18, x + 3, FLOOR - 15, WHITE)
    R.box(100, FLOOR - 12, 120, FLOOR - 1, ORANGE)
    R.box(102, FLOOR - 23, 118, FLOOR - 12, ORANGE)
    R.r(104, FLOOR - 19, 116, FLOOR - 18, CREAM)
    R.r(20, 40, 21, 44, SLATE)
    R.d.rounded_rectangle([12, 44, 30, 78], radius=3, fill=NAVY, outline=INK)
    for y in range(50, 76, 6):
        R.r(13, y, 29, y, BLUE)
    # Cold air along the floor (not across the door's frame: the door goes back over the redrawn room as drawn here).
    for x in range(4, width, 13):
        if x + 7 >= DOOR_X - 16 and x <= DOOR_X + 16:
            continue
        R.r(x, FLOOR - 7 - (x * 3) % 3, x + 7, FLOOR - 6 - (x * 3) % 3, FROST)
    return redecorated("coldroom", R)


def fort():
    """The children's blanket fort (the adjoining cabins, 232-302): sheets pegged over two chairs, down
    to the floor, a way in at each end; a torch glows through the cloth, a teddy keeps guard on top
    under a crayon notice. Drawn in front of her: she crawls through behind the sheet.
    assets/ship/rooms/adjoin-fort.png, 76 x 76, its foot on the floor."""
    W2, H2 = 76, 76
    im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    B2 = H2 - 1
    # The chairs' backs, standing up through the sheet at each end.
    for x in (6, 66):
        d.rectangle([x, B2 - 46, x + 3, B2], fill=CAB_WOOD, outline=CAB_WOOD_DARK)
    # The sheet: a white one and a blue one, sagging between the chairs, flaps held open at the ends.
    d.polygon([(2, B2), (6, B2 - 46), (38, B2 - 40), (38, B2)], fill="#f2f6f6", outline=GREY)
    d.polygon([(38, B2), (38, B2 - 40), (69, B2 - 46), (73, B2)], fill=BLUE_LIGHT, outline=GREY)
    for x in range(42, 70, 7):
        d.line([(x, B2 - 40 - (x - 38) // 6), (x + 1, B2 - 1)], fill=BLUE)
    for x in range(10, 36, 9):
        d.line([(x, B2 - 44 + (x - 6) // 6), (x - 1, B2 - 1)], fill=PALE)
    # The torch inside, glowing through the cloth.
    d.ellipse([26, B2 - 26, 50, B2 - 6], fill="#fbff86")
    d.ellipse([31, B2 - 22, 45, B2 - 10], fill=WHITE)
    # The ways in: dark flaps at the ends.
    d.polygon([(2, B2), (5, B2 - 24), (13, B2)], fill="#3e3546")
    d.polygon([(73, B2), (70, B2 - 24), (62, B2)], fill="#3e3546")
    # Clothes pegs along the ridge; the teddy; the notice.
    for x in (12, 62):
        d.rectangle([x, B2 - 49, x + 1, B2 - 44], fill=RED)
    d.ellipse([32, B2 - 54, 44, B2 - 40], fill=WOOD, outline=INK)
    d.ellipse([34, B2 - 63, 42, B2 - 53], fill=WOOD, outline=INK)
    for x in (34, 41):
        d.ellipse([x - 1, B2 - 65, x + 2, B2 - 62], fill=WOOD, outline=INK)
    d.point((36, B2 - 58), fill=INK)
    d.point((40, B2 - 58), fill=INK)
    d.rectangle([37, B2 - 56, 39, B2 - 55], fill=WOOD_LIGHT)
    d.rectangle([16, B2 - 36, 30, B2 - 28], fill=WHITE, outline=INK)
    d.line([(18, B2 - 34), (28, B2 - 34)], fill=RED)
    d.line([(18, B2 - 31), (25, B2 - 31)], fill=RED)
    palettize(im).save(OUT / "adjoin-fort.png")
    # Redrawn in place (the user's choice of 2026-11-24, 3): tools/redecorate_rooms.py's fort, its outline as drawn here.
    from redecorate_rooms import fort as redecorate
    im = redecorate()
    im.save(OUT / "adjoin-fort.png")
    return im


def medical(width):
    """The Medical Center, deck 3 (plan-the-rest §7j; the user, 2026-12-07: "Modern cruise ship medical bay", approved). Not
    drawn here: assets/source/ship/redeco/medical/ (its README) has the rough, its redraws and how they were put together
    into D.png; its door the atlas's own, its porthole's glass cleared for the live sea."""
    im = Image.open(ROOT / "assets" / "source" / "ship" / "redeco" / "medical" / "D.png").convert("RGBA")
    stand(im, "door-crew", 227)
    # The glass: out from the porthole's middle to its dark inner rim, row by row (the rim's grey too, but for the two rows
    # of haze on the drawn horizon).
    px, mid = im.load(), 122
    for y in range(60, 77):
        for way in (-1, 1):
            x = mid if way > 0 else mid - 1
            while True:
                r, g, b, _ = px[x, y]
                if r + g + b < 330 and b < 130 or (b - r < 45 and y not in (66, 67)) or abs(x - mid) > 10:
                    break
                px[x, y] = (0, 0, 0, 0)
                x += way
    im.save(OUT / "medical.png")
    return im


DRAW = {"crewcabin": crewcabin, "medical": medical, "laundry": laundry, "store": store, "smcabin": smcabin, "pantry": pantry, "galley": galley,
        "maid6": maid6, "lifeboat": lifeboat, "dressing": dressing, "lighting": lighting,
        "cleanup": cleanup, "balcabin9": balcabin9, "adjoin": adjoin, "coldroom": coldroom, "restroom": restroom,
        "balcabin8m": balcabin8m, "balcabin8a": balcabin8a, "balcabin9a": balcabin9a, "balcabin10a": balcabin10a,
        "guest10": guest10, "nook": nook}


def main():
    argv = sys.argv[1:]
    preview = argv[argv.index("--preview") + 1] if "--preview" in argv else None
    args = [a for a in argv if not a.startswith("--") and a != preview]
    widths = {r["id"]: r["width"] for r in ROOMS}
    done = []
    for name, fn in DRAW.items():
        if args and name not in args:
            continue
        done.append((name, fn(widths[name])))
        print("wrote", (OUT / f"{name}.png").relative_to(ROOT))
    if preview:
        out = preview
        sheet = Image.new("RGBA", (max(im.width for _, im in done), H * len(done) + 4 * len(done)), "#1a141c")
        for i, (_, im) in enumerate(done):
            sheet.alpha_composite(im, (0, i * (H + 4)))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out)


if __name__ == "__main__":
    main()
