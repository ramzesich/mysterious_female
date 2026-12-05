"""Row 86: him through his doors (the user, points 2 to 5: "He should come in through the door"; "The door in the
corridor should be slightly open, that yellow-line door that we already have"; "The door in the cabin view has to be open
in the same way (opposite direction)"; "he should leave through the door").
  cabin     the alarm rings, his cabin's door swings wider (toward us, from ajar), he comes in from beyond its right jamb
            (hidden past x 195, the door's right edge) and walks to his bed in front of its leaf; the door swings back to
            ajar; he lies down and sleeps (the approved clips, try 1 cleaned)
  corridor  5 s after she has left: his corridor door (the game's ajar one) swings wider into the cabin, he comes out from
            beyond its hinge-side jamb, sleepwalking, in front of the leaf, and on to his round; the door back to ajar
The doors by `assets/source/people/sleepwalker-raw/door/door_rule.py`. He stands as in the corridor (lowest row 1 px under
the floor line). -> r86-doors-cabin.gif, r86-doors-corridor.gif (3x), r86-doors.png (frames, 3x)"""
import sys
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SW = ROOT / "assets/source/people/sleepwalker-raw"
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(SW / "door"))
import walk  # noqa: E402
import door_rule as DR  # noqa: E402

spec = importlib.util.spec_from_file_location("c", HERE / "r86_cabin.py"); C = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]
room0 = Image.open(ROOT / "assets/source/ship/redeco/sleeper6/sleeper6-s5m.png").convert("RGBA")
clock = (lambda c: c.crop(c.getbbox()))(Image.open(ROOT / "assets/source/things/tries/alarm-clock/f16.png").convert("RGBA"))
FLOOR, STAND, JAMB = 128, 81, 195
home = [Image.open(SW / "clips/raw/home-1" / f"{i}.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT) for i in range(8)]
walkf = [Image.open(SW / "clips/raw/walk-1" / f"{i}.png").convert("RGBA") for i in range(8)]
lie = [Image.open(SW / "clips/rlie-1-fix" / f"{i}.png").convert("RGBA") for i in range(13)]


def drop(fr):
    low = fr.getbbox()[3] - 1
    return round(3 * max(0.0, min(1.0, (low - 65) / 21)))


def ease(a, b, n):
    return [a + (b - a) * (1 - (1 - k / (n - 1)) ** 2) for k in range(n)]


def cabin_frame(deg, him=None, at=(0, 0), ring=False, t=0):
    im = room0.copy()
    cx = 15 + ((1 if (t // 2) % 2 else -1) if ring else 0)
    im.alpha_composite(clock, (cx - clock.width // 2, FLOOR - 30 - clock.height))
    if ring:
        d = ImageDraw.Draw(im)
        for r in ((5, 8) if (t // 2) % 2 else (7, 10)):
            d.arc((15 - r, FLOOR - 37 - r, 15 + r, FLOOR - 37 + r), 200, 340, fill=(255, 220, 0))
    # (Over the drawn shut door: the wall's own picture where the door stood, then the door at its angle.)
    im.alpha_composite(DR.cabin(deg, room0), (167, 48 - DR.G))
    if him is not None:
        layer = Image.new("RGBA", im.size); layer.alpha_composite(him, at)
        px = layer.load()
        for y in range(layer.height):
            for x in range(JAMB + 1, layer.width):
                px[x, y] = (0, 0, 0, 0)
        im.alpha_composite(layer)
    return im


seq, t = [], 0
for _ in range(3):
    seq.append((cabin_frame(29, ring=True, t=t), 100)); t += 1
# (The door swings open as he comes in, together: the user, "The opening of the door and him entering should happen
# simultaneously, without a delay".)
opening = ease(29, 70, 4)
x, k = JAMB + 8.0, 0
while x > 112:
    deg = opening[k] if k < len(opening) else 70 if x > JAMB - 40 else max(29, 70 - (JAMB - 40 - x) * 2)
    seq.append((cabin_frame(deg, home[k % 8], (round(x) - 46, FLOOR - STAND), ring=t < 30, t=t), 100)); x -= 3.5; k += 1; t += 1
# (Frame 9 the generator's smeared in-between, its duvet half drawn: left out, 10 held twice.)
for i in [1, 2, 3, 4, 5, 6, 7, 8, 10, 10, 11, 12]:
    seq.append((cabin_frame(29, lie[i], (0, 40 + drop(lie[i])), ring=t < 30, t=t), 100)); t += 1
for _ in range(12):
    seq.append((cabin_frame(29, lie[12], (0, 40)), 100))
cab = [im for im, _ in seq]
big = [im.convert("RGB").resize((720, 432), Image.NEAREST) for im in cab]
big[0].save(HERE / "r86-doors-cabin.gif", save_all=True, append_images=big[1:], duration=[d for _, d in seq], loop=0)

# The corridor: his door (60.9 m) on the corridor's strip.
base = Image.open(walk.OUT / "r86-strip.png").convert("RGBA")
x0 = walk.x_of(50)
a = walk.x_of(59.3) - x0 - 240
crop = base.crop((a, 0, a + 480, base.height))
P = lambda m: walk.x_of(m) - x0 - a
F = walk.TOP
dx = round(P(60.9)) - 17                      # (the door picture's left; 34 wide, its foot on the floor)
hinge = dx + 28
spec2 = importlib.util.spec_from_file_location("r", HERE / "r86_rough.py"); R = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(R)
wall = base.getpixel((walk.x_of(60.9 - 1.6) - x0, F - 70))
R.pillows(ImageDraw.Draw(crop), round(P(60.9)) - 36, lambda c: tuple(int(v * 0.8 + wc * 0.2) for v, wc in zip(c, wall)))


def corridor_frame(deg, him=None, at=(0, 0)):
    im = crop.copy()
    im.alpha_composite(DR.corridor(deg), (dx, F - 74))
    if him is not None:
        layer = Image.new("RGBA", im.size); layer.alpha_composite(him, at)
        px = layer.load()
        # (Past the hinge-side jamb he is still in the cabin: hidden there all the way out, his duvet's end too.)
        for y in range(layer.height):
            for xx in range(hinge + 1, layer.width):
                px[xx, y] = (0, 0, 0, 0)
        im.alpha_composite(layer)
        # (He comes from inside the cabin: its leaf, which swings away from us into the cabin, is in front of him until he
        # is through; only the leaf, not the frame he steps out past.)
        door = DR.corridor(deg)
        dp = door.load()
        leaf = Image.new("RGBA", im.size)
        lp = leaf.load()
        for y in range(5, 74):
            for xx in range(5, 29):
                c = dp[xx, y]
                if c[3] and c[:3] != DR.LIGHT[:3]:
                    lp[dx + xx, F - 74 + y] = c
        im.alpha_composite(leaf)
    return im


cseq = []
for _ in range(4):
    cseq.append((corridor_frame(29), 100))
x, k = hinge + 8.0, 0
while x > P(56.2):
    deg = opening[k] if k < len(opening) else 70 if x > dx - 20 else max(29, 70 - (dx - 20 - x) * 2)
    cseq.append((corridor_frame(deg, walkf[k % 8].transpose(Image.FLIP_LEFT_RIGHT), (round(x) - 48, F - STAND)), 70)); x -= 2; k += 1
big = [im.convert("RGB").resize((1440, im.height * 3), Image.NEAREST) for im, _ in cseq]
big[0].save(HERE / "r86-doors-corridor.gif", save_all=True, append_images=big[1:], duration=[d for _, d in cseq], loop=0)

# A sheet: the cabin's coming in, and the corridor's coming out, every few frames.
Z = 3
pick_c = [cab[i] for i in (2, 3, 4, 5, 7, 9)]
pick_r = [cseq[i][0] for i in (4, 6, 8, 12, 18, 26)]
sheet = Image.new("RGB", (6 * (120 * Z + 4), 2 * (96 * Z + 4)), (255, 255, 255))
for k, im in enumerate(pick_c):
    sheet.paste(im.crop((100, 40, 220, 136)).convert("RGB").resize((120 * Z, 96 * Z), Image.NEAREST), (k * (120 * Z + 4), 0))
for k, im in enumerate(pick_r):
    sheet.paste(im.crop((dx - 76, F - 90, dx + 44, F + 6)).convert("RGB").resize((120 * Z, 96 * Z), Image.NEAREST), (k * (120 * Z + 4), 96 * Z + 4))
sheet.save(HERE / "r86-doors.png")
print(len(cab), len(cseq))
