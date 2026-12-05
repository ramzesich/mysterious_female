"""Row 87: the new kid's clips at the sticker door, composed at the game's px over the game's picture of the place
(r87-strip.png), the door's own ajar picture: he steps into the doorway (walk), squirt to the smirk (its frame 3, the
smirk, held while the jet runs 1.2 s, the jet by the rough's rule from his nozzle to the floor at 44.2 m), the squirt's end, a step
back in; his back behind the wall's edge throughout. 30 a second. -> r87-kid-play.gif (x3), r87-kid-play.png (frames)"""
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
edge = door_left + 4
atlas = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
J = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]
pic = lambda n: atlas.crop((J[n]["frame"]["x"], J[n]["frame"]["y"], J[n]["frame"]["x"] + J[n]["frame"]["w"], J[n]["frame"]["y"] + J[n]["frame"]["h"]))
shut, ajar = pic("door-cabin-stickers-1-bg"), pic("door-cabin-stickers-1-ajar-bg")
SRC = ROOT / "assets/source/people/kid"
clip = lambda c: [shrunk(Image.open(f).convert("RGBA"), 0.76, True) for f in sorted((SRC / c).glob("*.png"), key=lambda f: int(f.stem))]
WALK, SQ = clip("walk"), clip("squirt")
bb = SQ[0].getbbox()
OUT_X = edge - bb[0] - 6            # out: 3 px further than the mock, the squirt's kick leans him back 2
IN_X = edge - bb[2]                 # all of him behind the wall
LAND = walk.x_of(44.2) - x0
DROP = 1                            # 1 px under the floor line (the user)
HOLD = 3                            # the frame held while the jet runs: the smirk (the user: it stays while he shoots)


def nozzle(k):
    a = k.load()
    o = [(x, y) for y in range(k.height) for x in range(k.width) if a[x, y][3] and a[x, y][0] > 180 and 80 < a[x, y][1] < 175 and a[x, y][2] < 90]
    mx = max(x for x, _ in o)
    return mx + 1, round(sum(y for x, y in o if x >= mx - 1) / len([1 for x, y in o if x >= mx - 1]))


def jet(img, mx, my, k):
    d = ImageDraw.Draw(img)
    L, H0 = LAND - mx, F - my
    reach = min(1, k * 6)
    n = max(4, int(L * reach / 2))
    for i in range(n + 1):
        f = i / n * reach
        x = mx + L * f
        y = min(F - 2, round(F - (H0 + 10 * f - (H0 + 10) * f * f)))
        d.rectangle((x - 1, y, x, y), fill=(143, 211, 255)); d.rectangle((x - 1, y + 1, x, y + 1), fill=(77, 155, 230))
        if (i + int(k * 30)) % 6 < 2:
            d.rectangle((x - 1, y, x, y), fill=(255, 255, 255))


def frame(kid_img, kx, door, k_jet=None):
    img = base.copy()
    img.alpha_composite(door, (door_left, F - door.height))
    if kid_img is not None:
        k = kid_img.copy()
        cut = edge - kx
        if cut > 0:
            k.paste((0, 0, 0, 0), (0, 0, min(cut, k.width), k.height))
        img.alpha_composite(k, (kx, F - kid_img.getbbox()[3] + DROP))
        if k_jet is not None:
            mx, my = nozzle(kid_img)
            jet(img, kx + mx, F - kid_img.getbbox()[3] + DROP + my, k_jet)
    return img.crop((door_left - 40, F - 90, door_left + 200, F + 8))


frames = []
for i in range(9):                                   # shut, then ajar
    frames.append(frame(None, 0, shut if i < 6 else ajar))
for i in range(12):                                  # out: two steps of his walk, 0.4 s
    t = i / 11
    frames.append(frame(WALK[(i * 8 // 30 * 1 + i // 4) % len(WALK)] if i < 11 else SQ[0], round(IN_X + (OUT_X - IN_X) * t), ajar))
for i in range(HOLD + 1):                            # squirt to the smirk, 11 a second
    for _ in range(3):
        frames.append(frame(SQ[i], OUT_X, ajar))
for i in range(36):                                  # the jet, 1.2 s, the smirk held
    frames.append(frame(SQ[HOLD], OUT_X, ajar, i / 36))
for i in range(HOLD + 1, len(SQ)):
    for _ in range(3):
        frames.append(frame(SQ[i], OUT_X, ajar))
for i in range(12):                                  # back in
    t = i / 11
    frames.append(frame(WALK[(11 - i) // 4 % len(WALK)], round(OUT_X + (IN_X - OUT_X) * t), ajar))
for i in range(9):
    frames.append(frame(None, 0, ajar if i < 3 else shut))
Z = 3
big = [f.convert("RGB").resize((f.width * Z, f.height * Z), Image.NEAREST) for f in frames]
big[0].save(HERE / "r87-kid-play.gif", save_all=True, append_images=big[1:], duration=33, loop=0)
pick = [12, 20, 26, 32, 45, 60, 75, 84]
W = Image.new("RGB", (frames[0].width * 4 * 2, frames[0].height * 2 * 4), (20, 20, 28))
for n, i in enumerate(pick):
    W.paste(frames[i].convert("RGB").resize((frames[0].width * 2, frames[0].height * 2), Image.NEAREST), ((n % 4) * frames[0].width * 2, (n // 4) * frames[0].height * 2))
W = W.crop((0, 0, frames[0].width * 8, frames[0].height * 4))
W.save(HERE / "r87-kid-play.png")
print(len(frames), "frames")
