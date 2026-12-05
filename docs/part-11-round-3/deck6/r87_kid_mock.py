"""Row 87: how the kid could show at the sticker door, mocked from the pool kid's own built frame (squirt, gun out),
over the game's picture of the place (r87-strip.png) with the door's own ajar picture; flat, no generation.
  A  he leans out of the door's gap: what is right of the gap's edge is behind the leaf
  B  he steps out in front of the door and squirts, then goes back in
-> r87-kid-mock.png (3x)"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import walk  # noqa: E402

base = Image.open(walk.OUT / "r87-strip.png").convert("RGBA")
x0 = walk.x_of(34)
F = walk.TOP
door_left = 2428 - x0
atlas = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
fr = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]["door-cabin-stickers-1-ajar-bg"]["frame"]
ajar = atlas.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
m = json.loads((ROOT / "assets/sprites/people.json").read_text(encoding="utf8"))
sh = Image.open(ROOT / "assets/sprites/people.png").convert("RGBA")
C, cols = m["cell"], m["cols"]
n = m["people"]["kid"]["anims"]["squirt"][5]
kid = sh.crop(((n % cols) * C, (n // cols) * C, (n % cols) * C + C, (n // cols) * C + C)).transpose(Image.FLIP_LEFT_RIGHT)
bb = kid.getbbox()
gap = door_left + 5          # the gap's lit columns 4 to 7


def arc(img, mx, my):
    d = ImageDraw.Draw(img)
    L, H0 = 158, F - my
    for i in range(0, L, 2):
        f = i / L
        h = H0 + 10 * f - (H0 + 10) * f * f
        y = round(F - h)
        d.rectangle((mx - i - 1, y, mx - i, y), fill=(143, 211, 255))
        d.rectangle((mx - i - 1, y + 1, mx - i, y + 1), fill=(77, 155, 230))


def scene(kind):
    img = base.copy()
    img.alpha_composite(ajar, (door_left, F - ajar.height))
    if kind == "A":
        # his body's back edge at the gap's far side: everything of him right of it is behind the leaf
        kx = gap + 3 - (bb[0] + bb[2]) // 2 - 6
        k = kid.copy()
        cut = gap + 3 - kx
        k.paste((0, 0, 0, 0), (cut, 0, C, C))
        img.alpha_composite(k, (kx, F - C))
    else:
        kx = door_left - bb[2] + 2
        img.alpha_composite(kid, (kx, F - C))
    # the gun's muzzle: his leftmost non-empty pixel in the gun's rows
    a = kid.load()
    rows = [y for y in range(C) if any(a[x, y][3] and a[x, y][1] > 150 and a[x, y][0] < 150 for x in range(C))]
    my = rows[len(rows) // 2]
    mxs = min(x for x in range(C) if a[x, my][3])
    if kind == "A":
        mxs = max(mxs, 0)
    arc(img, kx + mxs - 1, F - C + my)
    return img.crop((door_left - 190, F - 100, door_left + 70, F + 10))


A, B = scene("A"), scene("B")
Z = 3
out = Image.new("RGB", (A.width * Z * 2 + 12, A.height * Z + 24), (20, 20, 28))
for i, (img, t) in enumerate([(A, "A  he leans out of the gap"), (B, "B  he steps out in front of the door")]):
    out.paste(img.resize((img.width * Z, img.height * Z), Image.NEAREST), (i * (A.width * Z + 12), 0))
    ImageDraw.Draw(out).text((i * (A.width * Z + 12) + 6, A.height * Z + 6), t, fill=(255, 255, 255))
out.save(HERE / "r87-kid-mock.png")
print(HERE / "r87-kid-mock.png", bb)
