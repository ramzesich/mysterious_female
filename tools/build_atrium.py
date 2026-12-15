"""The atrium's double staircase and its two glass lifts (the user's stairs overhaul, 2026-12-11): the approved pieces
in `assets/source/atrium-stairs/` (its README has the jobs, the geometry and what the user corrected) into
`assets/ship/atrium/`, in their own colours; the staircase's two pictures and the pier washed 12% toward the corridor wall
(`WASH`).

    python tools/build_atrium.py

- `stairs-back.png`, `stairs-front.png` (288 x 192): what is behind her on the staircase (the steps, the base steps, the
  inner rail) and what is in front of her (the outer cream band, the brass balustrade, the handrail, the newels). Both
  halves, the left the mirror of the right; the atrium's middle at column 144, deck 5's floor line the bottom edge.
- `pier.png` (160 x 144): one deck of the lifts' pier; it repeats up the atrium, its top row on a deck's floor line.
- `tubes.png` (160 x 128): the two glass tubes on deck 5, drawn by rule (PixelLab's came as steel pipes), see-through.
- `car.png`, `car-front.png` (64 x 96): a glass car, its panes see-through, and the part of it in front of whoever rides
  (its sill and corner posts); row 88 is the floor she stands on.
- `leaf.png` (26 x 68): one glass door leaf, by rule.

**The atrium's walls** (the user's visual overhaul, 2026-12-12: "Let's start with the background"; option B of three,
"Let's not put windows on deck 5", Guest Services "more like on my photos"), from `assets/source/atrium/` (its README
has the jobs), laid by rule along the atrium, 960 x 128 a deck (x from the atrium's forward end, a deck's ceiling at
row 0, its floor line under row 127), in their own colours (the column and the pilasters washed 12%, `WASH`):

- `wall-upper.png` (decks 8 to 10): the cream wall, a white cornice with its hidden light, a white panelled band, a
  plain field (the paintings hang there), a brass dado, low panels, a skirting.
- `wall-6.png`, `wall-7.png`: the same cornice, band and skirting with the ship's tall windows (84 px: three narrow
  panes, a crossbar, drapes and sheers) and burl pilasters, fitted between the columns' edges and the lifts' pier; deck
  7's two outer bays are solid (the plaque walls). `glass-6.png`, `glass-7.png`: what hangs in front of the glass (the
  drapes, the sheers, the mullions, the crossbar), drawn over the live sea the game shows in the panes.
- `wall-5.png`: the cream wall, and behind the aft bay Guest Services' dark fluted wall with its small lights and a
  wall screen.
- `column.png` (34 x 128, its middle at column 17): a burl column with its gold collar and foot band; the game stands
  one at each of the four pillars' places on every deck, over the walls, the windows and deck 7's plaque panels.
- `counter.png`: Guest Services' counter, washed as deck 5's background props are (`tools/wash_levels.py`).
- `walls.json`: which wall each deck has, the columns' middles, each deck's panes, where the counter stands.
"""

import json

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "atrium-stairs"
OUT = ROOT / "assets" / "ship" / "atrium"
WALLS = ROOT / "assets" / "source" / "atrium"

# The staircase's geometry, as the roughs drew it (`assets/source/atrium-stairs/roughs_stairs.py`); world px.
CX, Y5, Y6, RISE = 4904, 1424, 1280, 8
C, RIN, RMID, ROUT, TH, STEPS = 30, 46, 73, 100, 120, 16
LAND = Y5 - 2 * RISE
W, H = 144, 192                       # a half's canvas: world x from CX, its bottom edge the floor
TOP = Y5 - H
PIER = 80                             # the pier's half width
GREEN = (0, 255, 0)


def key(im):
    """Green out: a pixel is the ground where green leads red and blue by far; a fringe pixel loses its spill."""
    a = np.asarray(im.convert("RGB")).astype(int).copy()
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lead = g - np.maximum(r, b)
    alpha = np.where(lead > 70, 0, 255)
    a[..., 1] = np.where((lead > 12) & (alpha > 0), np.maximum(r, b) + 6, g)
    return Image.fromarray(np.dstack([a, alpha]).astype("uint8"), "RGBA")


def steps():
    """The steps' half: the picture's own treads laid as the two base steps (the rough had hidden the lower one); the
    inner rail past the tube's side taken out, it is behind the tubes; the top tread's face on deck 6 halved."""
    import math
    im = Image.open(SRC / "back-t21.png").convert("RGB")
    d = ImageDraw.Draw(im)
    k = 10
    th = math.radians(TH * k / STEPS)
    bx, by = int(round(C + RIN * math.sin(th))) + 2, (LAND - RISE * (k + 1) - 4) - TOP
    band = im.crop((bx, by, bx + 44, by + 8))
    d.rectangle([0, H - 20, 46, H - 1], fill=GREEN)
    edge = band.getpixel((20, 5))
    im.paste(band.crop((0, 0, 41, 8)), (0, H - 12))
    d.rectangle([0, H - 4, 40, H - 1], fill=edge)
    im.paste(band.crop((2, 0, 35, 8)), (0, H - 20))
    # (The user: "The parts that I circled in blue, should not be visible. They are behind the tubes"; then "Fill the
    # circled gap. On both sides": only what is behind the pier itself, to its edge.)
    d.rectangle([0, 0, PIER - 1, 1279 - TOP], fill=GREEN)
    # (The user: on deck 6 "the green strip should be shorter (in height) at least two times": the top tread's lit row
    # and one row of its carpet.)
    t = 1276 - TOP
    lit, body = im.crop((PIER, t, W, t + 1)), im.crop((PIER, t + 3, W, t + 4))
    d.rectangle([PIER, t, W - 1, t + 3], fill=GREEN)
    im.paste(lit, (PIER, t + 2))
    im.paste(body, (PIER, t + 3))
    return key(im)


def both(half):
    out = Image.new("RGBA", (W * 2, H))
    out.alpha_composite(half, (W, 0))
    out.alpha_composite(half.transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
    return out


def car():
    a = np.asarray(Image.open(SRC / "car-33.png").convert("RGB")).astype(int).copy()
    h, w = a.shape[:2]
    lead = lambda: a[..., 1] - np.maximum(a[..., 0], a[..., 2])
    # The green left inside the cabin's outline (a notch at its lower left corner): each such pixel takes the one under it.
    for _ in range(3):
        L = lead()
        for y in range(h - 2, 0, -1):
            for x in range(1, w - 1):
                if L[y, x] > 12 and L[y + 1, x] <= 12 and L[y - 1, x] <= 12 and (L[y, x - 1] <= 12 or L[y, x + 1] <= 12):
                    a[y, x] = a[y + 1, x]
                elif 12 < L[y, x] <= 70 and L[y + 1, x] <= 12:
                    a[y, x] = a[y + 1, x]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    alpha = np.full(r.shape, 255)
    alpha[(g - np.maximum(r, b)) > 70] = 0
    a[..., 1] = np.where(((g - np.maximum(r, b)) > 12) & (alpha > 0), np.maximum(r, b) + 6, g)
    solid = alpha.copy()
    glass = (b > r + 25) & (b > 150) & (alpha > 0)        # the pale blue panes: see-through
    glass[:, :7] = False
    glass[:, 57:] = False                                  # (the corner posts stay solid)
    alpha[glass] = 120
    whole = Image.fromarray(np.dstack([a, alpha]).astype("uint8"), "RGBA")
    # In front of whoever rides: the sill (from row 81, her floor is row 88) and the two corner posts.
    front = solid.copy()
    front[:81, 7:57] = 0
    return whole, Image.fromarray(np.dstack([a, front]).astype("uint8"), "RGBA")


def tubes():
    """The two glass tubes on deck 5, from the slab over it to the floor: a tint, its edges, two glints, chrome rings."""
    h = 128
    im = Image.new("RGBA", (PIER * 2, h))
    d = ImageDraw.Draw(im)
    for cx in (PIER - 38, PIER + 38):
        d.rectangle([cx - 36, 0, cx + 36, h - 1], fill=(160, 210, 240, 34))
        d.rectangle([cx - 30, 0, cx - 28, h - 1], fill=(255, 255, 255, 90))
        d.rectangle([cx + 24, 0, cx + 24, h - 1], fill=(255, 255, 255, 60))
        for ex in (cx - 36, cx + 36):
            d.line([ex, 0, ex, h - 1], fill=(214, 236, 246, 230))
        d.rectangle([cx - 37, h - 5, cx + 37, h - 1], fill=(170, 180, 190, 255))
        d.line([cx - 37, h - 5, cx + 37, h - 5], fill=(230, 236, 240, 255))
        d.rectangle([cx - 37, 0, cx + 37, 3], fill=(170, 180, 190, 255))
        d.rectangle([cx - 36, h - 64, cx + 36, h - 63], fill=(190, 200, 210, 255))
    return im


def leaf():
    """A glass door leaf of the car: between its roof cap and its sill, half the way between its corner posts."""
    im = Image.new("RGBA", (26, 68))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 25, 67], fill=(150, 200, 232, 70))
    d.rectangle([0, 0, 25, 0], fill=(170, 180, 190, 255))
    d.line([13, 2, 13, 65], fill=(255, 255, 255, 60))
    d.line([0, 0, 0, 67], fill=(214, 236, 246, 200))
    d.line([25, 0, 25, 67], fill=(214, 236, 246, 200))
    return im


# The walls' geometry, px from the atrium's forward end: the four columns' middles (the game's old pillars' places, 28 px
# wide now), the bays between the columns' edges and the lifts' pier (which stands at 408 to 568), the counter's middle
# (the receptionist at 99.55 m stands behind it between a monitor and the card holder).
WALL_W, WALL_H = 960, 128
COLUMNS = [27, 235, 725, 933]
BAYS = {"A": (41, 221), "B": (249, 408), "C": (568, 711), "D": (739, 919)}
COUNTER_X = 856
WINDOW = 84
DECK_WALLS = {5: "5", 6: "6", 7: "7", 8: "upper", 9: "upper", 10: "upper"}
# The atrium's architecture washed toward the corridor wall (the user, 2026-12-12: "wash out the new atrium columns, glass
# lift columns"; of 12%, 20% and 35% shown in the game, "Let's do 12"): the columns, the lifts' pier and the burl pilasters
# between the windows, on every deck; then the double staircase, both its pictures (of 8% and 12%, "12").
WASH = 12


def washed(im, k=WASH / 100):
    """A picture washed k of the way toward the corridor wall, its alpha kept."""
    from build_ship_art import WALL
    a = np.asarray(im.convert("RGBA")).astype(float)
    a[..., :3] += (np.array(WALL, float) - a[..., :3]) * k
    return Image.fromarray(np.round(a).astype("uint8"), "RGBA")


def walls():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import wash_levels
    from build_ship_art import WALL as CORRIDOR
    gc = Image.open(WALLS / "wall-cream.png").convert("RGB")
    gw = Image.open(WALLS / "windows.png").convert("RGB")
    gf = Image.open(WALLS / "guest-services-wall.png").convert("RGB")
    W, H = WALL_W, WALL_H

    # The cream wall: the redraw's 96 px between two of its band's seams, repeated, a repeat's edge on the atrium's
    # middle; its large raised panels taken out (rows 37 to 96 are one plain column of the redraw): the paintings of
    # decks 8 to 10 hang there, and a panel's frame cut across them.
    upper = Image.new("RGB", (W, H))
    tile = gc.crop((88, 0, 184, H))
    for x in range(8 - 96, W, 96):
        upper.paste(tile, (x, 0))
    plain = gc.crop((186, 37, 187, 97))
    for x in range(W):
        upper.paste(plain, (x, 37))

    # The window wall: the cream wall's own cornice, band and skirting (one source, so that they run on unbroken where a
    # solid bay meets a glazed one); a white sill; windows of 84 from the redraw's own (its columns 32 to 115) and burl
    # pilasters between them (116 to 127). A bay's windows start at a column's edge; the second of the two bays by the
    # lifts runs on behind the pier.
    def window_wall(bays):
        im, glass, panes = upper.copy(), Image.new("RGBA", (W, H), (0, 0, 0, 0)), []
        for name in bays:
            a, b = BAYS[name]
            wins, pils = ([b - WINDOW, b - 2 * WINDOW - 12], [b - WINDOW - 12]) if name == "C" else ([a, a + WINDOW + 12], [a + WINDOW])
            im.paste(gw.crop((140, 112, 141, 120)).resize((b - a, 8)), (a, 112))
            for x0 in wins:
                im.paste(gw.crop((32, 37, 116, 120)), (x0, 37))
                # In front of the live view: the drapes with their sheers (2 to 19, 64 to 81 of the window), the two
                # mullions, the crossbar.
                for d0, d1 in ((2, 20), (26, 29), (55, 58), (64, 82)):
                    glass.paste(gw.crop((32 + d0, 39, 32 + d1, 112)).convert("RGBA"), (x0 + d0, 39))
                glass.paste(gw.crop((34, 55, 114, 57)).convert("RGBA"), (x0 + 2, 55))
                panes.append([x0 + 2, 39, WINDOW - 4, 73])
            for p in pils:
                im.paste(washed(gw.crop((116, 12, 128, 120))).convert("RGB"), (p, 12))
        return im, glass, panes

    upper.save(OUT / "wall-upper.png")
    panes = {}
    for deck, bays in ((6, "ABCD"), (7, "BC")):
        im, glass, panes[deck] = window_wall(bays)
        im.save(OUT / f"wall-{deck}.png")
        glass.save(OUT / f"glass-{deck}.png")

    # Deck 5: no windows (the user); Guest Services' fluted wall from the middle of one aft column to the middle of the
    # other, its ends behind them, under the cream wall's cornice.
    five = upper.copy()
    five.paste(gf.crop((0, 12, 208, H)), (COLUMNS[2], 12))
    five.save(OUT / "wall-5.png")

    # The column, cut by its own shape out of the cream wall's redraw (its shaft at 6 to 33, its collar and foot band a
    # px wider, its base two).
    col, g = Image.new("RGBA", (34, H), (0, 0, 0, 0)), gc.convert("RGBA")
    for y in range(12, H):
        x0, x1 = (4, 35) if y >= 124 else (5, 34) if (12 <= y <= 15 or 98 <= y <= 121) else (6, 33)
        for x in range(x0, x1 + 1):
            col.putpixel((x - 3, y), g.getpixel((x, y)))
    washed(col).save(OUT / "column.png")

    # The counter: green out, cut to its outline, washed toward the corridor wall by deck 5's level.
    c = Image.open(WALLS / "guest-services-counter.png").convert("RGBA")
    px = c.load()
    for y in range(c.height):
        for x in range(c.width):
            r, gg, b, _ = px[x, y]
            if gg > 120 and gg > r * 1.5 and gg > b * 1.5:
                px[x, y] = (0, 0, 0, 0)
    c = c.crop(c.getbbox())
    # (Its card holder taken off: at this size it read as the letter waiting for her: the user, 2026-12-14.)
    c.paste((0, 0, 0, 0), (48, 0, 62, 12))
    k = wash_levels.level(5, 99.8) / 100
    q = c.load()
    for y in range(c.height):
        for x in range(c.width):
            r, gg, b, a = q[x, y]
            if a:
                q[x, y] = tuple(round(v + (w - v) * k) for v, w in zip((r, gg, b), CORRIDOR)) + (a,)
    c.save(OUT / "counter.png")

    (OUT / "walls.json").write_text(json.dumps({
        "height": H, "first": 5, "walls": {str(d): n for d, n in DECK_WALLS.items()}, "columns": COLUMNS,
        "panes": {str(d): p for d, p in panes.items()}, "counter": COUNTER_X}, indent=1) + "\n", encoding="utf8")


def main():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    OUT.mkdir(parents=True, exist_ok=True)
    walls()
    washed(both(steps())).save(OUT / "stairs-back.png")
    washed(both(key(Image.open(SRC / "front-t11.png")))).save(OUT / "stairs-front.png")
    washed(Image.open(SRC / "pier-upper-32.png")).save(OUT / "pier.png")
    tubes().save(OUT / "tubes.png")
    whole, front = car()
    whole.save(OUT / "car.png")
    front.save(OUT / "car-front.png")
    leaf().save(OUT / "leaf.png")
    print("wrote", OUT.relative_to(ROOT), sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
