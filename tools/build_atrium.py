"""The atrium's double staircase and its two glass lifts (the user's stairs overhaul, 2026-12-11): the approved pieces
in `assets/source/atrium-stairs/` (its README has the jobs, the geometry and what the user corrected) into
`assets/ship/atrium/`, in their own colours.

    python tools/build_atrium.py

- `stairs-back.png`, `stairs-front.png` (288 x 192): what is behind her on the staircase (the steps, the base steps, the
  inner rail) and what is in front of her (the outer cream band, the brass balustrade, the handrail, the newels). Both
  halves, the left the mirror of the right; the atrium's middle at column 144, deck 5's floor line the bottom edge.
- `pier.png` (160 x 144): one deck of the lifts' pier; it repeats up the atrium, its top row on a deck's floor line.
- `tubes.png` (160 x 128): the two glass tubes on deck 5, drawn by rule (PixelLab's came as steel pipes), see-through.
- `car.png`, `car-front.png` (64 x 96): a glass car, its panes see-through, and the part of it in front of whoever rides
  (its sill and corner posts); row 88 is the floor she stands on.
- `leaf.png` (26 x 68): one glass door leaf, by rule.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "atrium-stairs"
OUT = ROOT / "assets" / "ship" / "atrium"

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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    both(steps()).save(OUT / "stairs-back.png")
    both(key(Image.open(SRC / "front-t11.png"))).save(OUT / "stairs-front.png")
    Image.open(SRC / "pier-upper-32.png").convert("RGBA").save(OUT / "pier.png")
    tubes().save(OUT / "tubes.png")
    whole, front = car()
    whole.save(OUT / "car.png")
    front.save(OUT / "car-front.png")
    leaf().save(OUT / "leaf.png")
    print("wrote", OUT.relative_to(ROOT), sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
