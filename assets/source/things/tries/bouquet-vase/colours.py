"""The vase's generated pictures set to the colours of the bouquet she catches (assets/ship/bouquet.png): pinks, greens and outline by their lightness, the vase's own on the palette.  python colours.py in.png out.png"""
import sys, colorsys, numpy as np
from PIL import Image
H = lambda s: [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) for x in s.split()]
PINK, GREEN = H("7a3045 c32454 f04f78 ed8099 fdcbb0"), H("165a4c 239063 1ebc73"); DARK, TEAL, PALE = H("2e222f")[0], H("0b5e65 0b8a8f 8ff8e2"), H("625565 9babb2 c7dcd0 ffffff")
lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
near = lambda c, ramp: min(ramp, key=lambda r: abs(lum(r) - lum(c)))
def main(src, dst):
    a = np.array(Image.open(src).convert("RGBA")); o = a.copy()
    for y, x in zip(*np.nonzero(a[..., 3])):
        c = tuple(int(v) for v in a[y, x, :3]); h, s, v = colorsys.rgb_to_hsv(*[q / 255 for q in c]); h *= 360
        o[y, x, :3] = DARK if v < 0.28 else near(c, PALE) if s < 0.22 else near(c, PINK) if h > 290 or h < 30 else near(c, GREEN) if 70 < h < 168 else near(c, TEAL) if h < 215 else near(c, PALE)
    Image.fromarray(o).save(dst)
if __name__ == "__main__": main(*sys.argv[1:3])
