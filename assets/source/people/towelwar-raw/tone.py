"""The sporty lady's tracksuit in another tone (the user, 2026-12-13: "Let's change the color tone of the woman on the right, to
contrast the towel more"): only the tracksuit's own turquoise, by hue, each shade keeping its step from light to dark; her white
stripes, visor, shoes, skin and outline untouched. `retone(im, name)`; run alone it writes still-11C to -11E from still-11B.

    python assets/source/people/towelwar-raw/tone.py"""
import colorsys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
# name: the tone's ramp, dark to light (Resurrect 64's purples, yellows, blues)
RAMPS = {"purple": ["#3e3546", "#6b3e75", "#905ea9", "#a884f3"], "yellow": ["#9e4539", "#e07a24", "#f9c22b", "#fbe06a"],
         "navy": ["#26274a", "#323353", "#484a77", "#4d65b4"]}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def suit(p, x, y):
    """Whether a pixel is her tracksuit's: turquoise, and hers by its place (the towel's mint ends at her fists)."""
    if not p[3] or not (x >= 93 or y >= 51):
        return False
    h, s, v = colorsys.rgb_to_hsv(*[c / 255 for c in p[:3]])
    return 0.44 < h < 0.60 and s > 0.28 and v > 0.16


def retone(im, name):
    im = im.copy()
    ramp = [rgb(c) for c in RAMPS[name]]
    px = [(x, y) for x in range(im.width) for y in range(im.height) if suit(im.getpixel((x, y)), x, y)]
    vs = sorted(sum(im.getpixel(q)[:3]) for q in px)
    lo, hi = vs[int(len(vs) * .03)], vs[int(len(vs) * .97)]
    for q in px:
        p = im.getpixel(q)
        k = min(1, max(0, (sum(p[:3]) - lo) / (hi - lo))) * (len(ramp) - 1)
        i = min(len(ramp) - 2, int(k))
        f = k - i
        im.putpixel(q, tuple(round(ramp[i][c] * (1 - f) + ramp[i + 1][c] * f) for c in range(3)) + (p[3],))
    return im


if __name__ == "__main__":
    src = Image.open(HERE / "still-11B.png").convert("RGBA")
    for n, name in (("11C", "purple"), ("11D", "yellow"), ("11E", "navy")):
        retone(src, name).save(HERE / f"still-{n}.png")
