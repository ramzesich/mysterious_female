"""Row 87: the new kid (try B, `aadbd9aa`) looking out from the left side of the sticker door, the door as it is (its own
ajar picture), facing aft; at the game's scale (the old kid's 45 px: `shrunk` of tools/build_people.py, 0.76). He stands
in the doorway: what of him is left of the opening's edge (the jamb's inner side, the door picture's column 4) is behind
the wall; the rest is in front of the leaf, swung into the cabin. The jet from his muzzle aft, in an arc to the floor
3.3 m on (44.2 m). Over the game's picture of the place (r87-strip.png). -> r87-kid-mock2.png (3x)"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import walk  # noqa: E402
from build_people import shrunk  # noqa: E402

base = Image.open(walk.OUT / "r87-strip.png").convert("RGBA")
x0 = walk.x_of(34)
F = walk.TOP
door_left = 2428 - x0
atlas = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
fr = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]["door-cabin-stickers-1-ajar-bg"]["frame"]
ajar = atlas.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
kid = shrunk(Image.open(ROOT / "assets/source/people/kid2-raw/tries/B/east.png").convert("RGBA"), 0.76)
bb = kid.getbbox()
print("kid", bb, "height", bb[3] - bb[1])
edge = door_left + 4                     # the opening's left edge


def scene(show_back):
    img = base.copy()
    img.alpha_composite(ajar, (door_left, F - ajar.height))
    # his back (left) about a third of his body behind the wall
    kx = edge - bb[0] - 9
    ky = F - bb[3]
    k = kid.copy()
    if not show_back:
        k.paste((0, 0, 0, 0), (0, 0, edge - kx, k.height))
    img.alpha_composite(k, (kx, ky))
    # the muzzle: his rightmost pixel in the gun's rows (the orange nozzle)
    a = kid.load()
    nz = [(x, y) for y in range(kid.height) for x in range(kid.width) if a[x, y][3] and a[x, y][0] > 180 and 80 < a[x, y][1] < 160 and a[x, y][2] < 90]
    mx = max(x for x, y in nz) + kx + 1
    my = round(sum(y for x, y in nz if x + kx + 1 >= mx - 2) / max(1, len([1 for x, y in nz if x + kx + 1 >= mx - 2]))) + ky
    d = ImageDraw.Draw(img)
    L, H0 = (walk.x_of(44.2) - x0) - mx, F - my
    for i in range(0, L, 2):
        f = i / L
        h = H0 + 10 * f - (H0 + 10) * f * f
        y = round(F - h)
        d.rectangle((mx + i, y, mx + i + 1, y), fill=(143, 211, 255))
        d.rectangle((mx + i, y + 1, mx + i + 1, y + 1), fill=(77, 155, 230))
    return img.crop((door_left - 60, F - 100, door_left + 220, F + 10))


A = scene(False)
Z = 3
out = Image.new("RGB", (A.width * Z, A.height * Z + 24), (20, 20, 28))
out.paste(A.resize((A.width * Z, A.height * Z), Image.NEAREST), (0, 0))
ImageDraw.Draw(out).text((6, A.height * Z + 6), "the new kid (B) looks out from the door's left side, the door as it is; the jet aft to 44.2 m", fill=(255, 255, 255))
out.save(HERE / "r87-kid-mock2.png")
print(HERE / "r87-kid-mock2.png")
