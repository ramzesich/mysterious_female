"""North-west's left part of the ring is north-east's (edit 2) right part, mirrored (the user, 2026-12-10: "the left part of
the ring looks bad. Can you replace it with the same part taken from the NE edit 2 and mirrored?"): in rows ROWS, what lies
left of his arm's outline in `north-west-base.png` (NW towel 2) is cleared, and north-east's mirrored pixels left of its
arm's outline laid in (its pinks and outline only), moved along so that the arms' outlines meet. Writes `north-west.png`."""
from PIL import Image

ROWS = range(29, 46)       # (from under the flamingo's neck, which stays north-west's own)
ring = lambda c: c[3] and ((c[0] > c[2] and c[0] > c[1] + 40) or sum(c[:3]) < 120)   # its pinks and its outline, not the towel
skin = lambda c: c[3] and c[0] > 150 and 110 < c[1] < 190 and c[2] < 150 and c[0] - c[2] > 60


def arm_left(im, y):
    px = im.load()
    xs = [x for x in range(8, 34) if skin(px[x, y])]
    return min(xs) if xs else None


nw = Image.open("north-west-base.png").convert("RGBA")
ne = Image.open("north-east.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
dx = arm_left(nw, 36) - arm_left(ne, 36)
out = nw.copy()
o, n = out.load(), ne.load()
for y in ROWS:
    a, b = arm_left(nw, y), arm_left(ne, y)
    if a is None or b is None:
        continue
    for x in range(0, a - 1):
        o[x, y] = (0, 0, 0, 0)
    for x in range(0, b - 1):
        if ring(n[x, y]) and 0 <= x + dx < a - 1:
            o[x + dx, y] = n[x, y]
# (A hole the lay-in left between the ring and his arm's outline: pink, the neck's pink over it, as north-west had there
# (the user, 2026-12-10: "it should be pink").)
for y in range(nw.height):
    for x in range(1, nw.width - 1):
        if not o[x, y][3] and o[x - 1, y][3] and o[x + 1, y][3] and y > 0 and o[x, y + 1][3]:
            o[x, y] = (0xe3, 0x4d, 0xa4, 255)
            print("hole filled", (x, y))
out.save("north-west.png")
print("dx", dx, {y: (arm_left(nw, y), arm_left(ne, y)) for y in ROWS})
