"""The open door (door-wide.png, an edit of the ajar one) cleaned by rule: the strips of plain yellow light the ajar picture
had, left and bottom, filled with the cabin's wall, skirting and carpet beside them; cut to the door's own 36 x 74, washed as
the doors beside it are: door-open.png, door-open-bg.png."""
from PIL import Image
from base import HERE

im = Image.open(HERE / "door-wide.png").convert("RGBA").crop((14, 3, 50, 77))
px = im.load()
yellow = lambda c: c[0] > 235 and c[1] > 225 and c[2] < 170
for y in range(74):
    row = [x for x in range(36) if yellow(px[x, y])]
    good = [x for x in range(4, 30) if not yellow(px[x, y]) and sum(px[x, y][:3]) > 250]
    for x in row:
        if good and y < 72:
            px[x, y] = px[min(good, key=lambda g: abs(g - x)) + (x % 3 if min(good) + 3 < 30 else 0), y]
        elif y >= 72:
            px[x, y] = px[x, 70]
im.save(HERE / "door-open.png")
bg = im.copy()
q = bg.load()
for y in range(74):
    for x in range(36):
        r, g, b, a = q[x, y]
        q[x, y] = tuple(round(c * 0.65 + w * 0.35) for c, w in zip((r, g, b), (232, 221, 200))) + (a,)
bg.save(HERE / "door-open-bg.png")
