"""Row 86: the sleepwalker's shuffle (`assets/source/people/sleepwalker-raw/clips/raw/<try>/`, PixMiniMax from h1, a loop of
one step) walking part of his round on the game's own picture of deck 6's corridor (`r86-strip.png`), with his door
ajar and the pillows as approved: his frames as generated, moved 2 px a frame (their planted foot's own slide) at 14.4
frames a second (0.6 m/s), aft to his turn, then mirrored forward. At the game's px, from the strip.
    python docs/part-11-round-3/deck6/r86_walk.py [walk-1]  ->  r86-walk.gif (2x) and r86-walk.png (frames, 3x)"""
import sys
import json
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import walk  # noqa: E402

spec = importlib.util.spec_from_file_location("r", HERE / "r86_rough.py"); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
TRY = sys.argv[1] if len(sys.argv) > 1 else "walk-1"
RAW = ROOT / "assets/source/people/sleepwalker-raw/clips/raw" / TRY
frames = [Image.open(RAW / f"{i}.png").convert("RGBA") for i in range(8)]   # (the 9th is the first again)
FEET = 81                                                                     # (their lowest row is 83: he stands 2 px lower, the user: "Move him 1px lower", then "1 more px down")
base = Image.open(walk.OUT / "r86-strip.png").convert("RGB")
x0 = walk.x_of(50)
a = walk.x_of(59.3) - x0 - 240
crop = base.crop((a, 0, a + 480, base.height)).convert("RGBA")
P = lambda m: walk.x_of(m) - x0 - a
atlas = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
g = json.loads((ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]["door-cabin-ajar-bg"]["frame"]
aj = atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"]))
crop.alpha_composite(aj, (round(P(r.DOOR)) - aj.width // 2, r.FLOOR - aj.height))
wall = base.getpixel((walk.x_of(r.DOOR - 1.6) - x0, r.FLOOR - 70))
D = ImageDraw.Draw(crop); wsh = lambda c: tuple(int(v * 0.8 + wc * 0.2) for v, wc in zip(c, wall))
r.pillows(D, round(P(r.DOOR)) - 36, wsh)
MID = 41                     # (his body's middle in the 96 px canvas: the torso's mean x over the loop, about 52; the
                             # cell's own middle 48 is used to place him, as the game does: the round's metres are his)
out, x, f, k = [], P(60.0), 1, 0
while len(out) < 140:
    fr = frames[k % 8]
    if f < 0:
        fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
    im = crop.copy()
    im.alpha_composite(fr, (round(x) - 48, r.FLOOR - FEET))
    out.append(im)
    x += 2 * f
    k += 1
    if f > 0 and x >= P(r.AFT_TURN):
        f = -1
    elif f < 0 and x <= P(r.FWD_TURN):
        f = 1
big = [o.convert("RGB").resize((960, o.height * 2), Image.NEAREST) for o in out]
big[0].save(HERE / "r86-walk.gif", save_all=True, append_images=big[1:], duration=70, loop=0)
Z = 3
cut = lambda o: o.crop((round(P(59.0)) - 60, r.FLOOR - 100, round(P(59.0)) + 140, r.FLOOR + 6))
sheet = Image.new("RGB", (4 * (200 * Z + 4), 2 * (106 * Z + 4)), (255, 255, 255))
for n, i in enumerate(range(0, 8)):
    sheet.paste(cut(out[i]).convert("RGB").resize((200 * Z, 106 * Z), Image.NEAREST), ((n % 4) * (200 * Z + 4), (n // 4) * (106 * Z + 4)))
sheet.save(HERE / "r86-walk.png")
print(len(out), "frames")
