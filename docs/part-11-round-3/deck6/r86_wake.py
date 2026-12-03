"""Row 86: the sleepwalker woken by her cry, on the corridor's own picture: his approved walk aft, the wake (`clips/raw/
wake-<n>/`: a start, a yawn, turned to us), standing aside drowsy 3 s (`clips/aside/aside-1.png`, as the wake ends), the
doze (`clips/raw/doze-<n>/`: asleep again, arms up, turned back to his walk), the walk on. 2 px lower than his frames.
    python docs/part-11-round-3/deck6/r86_wake.py  ->  r86-wake-<n>.gif (2x; wake n with doze n)"""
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
RAW = ROOT / "assets/source/people/sleepwalker-raw/clips/raw"
load = lambda t, n: [Image.open(RAW / t / f"{i}.png").convert("RGBA") for i in range(n)]
wf = load("walk-1", 8)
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
FEET = 81
def put(fr, x, note=None):
    im = crop.copy(); im.alpha_composite(fr, (round(x) - 48, r.FLOOR - FEET))
    if note:
        r.plate(ImageDraw.Draw(im), (round(x) - 40, r.FLOOR - 104), note, (0, 230, 255))
    return im
for n in (1, 2):
    wk, dz = load(f"wake-{n}", 13), load(f"doze-{n}", 9)
    seq, x = [], P(56.6)
    for k in range(24):
        seq.append((put(wf[k % 8], x), 70)); x += 2
    for k in range(1, 13):
        seq.append((put(wk[k], x, "Kisiunichka!!!" if k < 6 else None), 100))
    for k in range(30):
        seq.append((put(wk[12], x, f"aside, washed: {3 - k / 10:.1f} s"), 100))
    for k in range(1, 9):
        seq.append((put(dz[k], x), 100))
    for k in range(1, 25):
        x += 2; seq.append((put(wf[k % 8], x), 70))
    big = [im.convert("RGB").resize((960, im.height * 2), Image.NEAREST) for im, _ in seq]
    big[0].save(HERE / f"r86-wake-{n}.gif", save_all=True, append_images=big[1:], duration=[d for _, d in seq], loop=0)
print("ok")
