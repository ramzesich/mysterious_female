"""The rolling cup's base (11, the user, 2026-12-02: "The previous idea looked better, it just had two issues": "It's not
actually rolling, it is sliding. It is also a bit deformed"). From the chosen try (`cup2.png`): its straw taken out (its
reds in the lid's middle above the hole, filled from the lid's pixels beside them), then its cleaner right half mirrored
onto its left (its left edge had dents and gaps in the outline): `cup-base.png`; the straw is drawn back by rule at each
angle as it rolls (deck6_preview.py's `cup_at`).    python cup_base.py"""
from PIL import Image

im = Image.open("cup2.png").convert("RGBA")
im = im.crop(im.getbbox())                 # 16 x 18
w, h = im.size
px = im.load()


def red(c):
    return c[3] and c[0] > 150 and c[1] < 110


# the straw: the reds in the lid's middle columns above the hole (rows 0 to 8)
for y in range(0, 9):
    for x in range(5, 11):
        if red(px[x, y]):
            # the lid's plain ring two px out on the same row, the lighter side (its top is lit)
            cand = [px[x + d, y] for d in (-2, 2, -3, 3) if 0 <= x + d < w and px[x + d, y][3] and not red(px[x + d, y])]
            if cand:
                px[x, y] = max(cand, key=lambda c: sum(c[:3]))
# the right half (columns 8..15) mirrored onto the left (7..0)
for y in range(h):
    for x in range(w // 2):
        px[x, y] = px[w - 1 - x, y]
im.save("cup-base.png")
print(im.size)
