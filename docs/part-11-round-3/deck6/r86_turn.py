"""Row 86: the sleepwalker's turn (`clips/raw/turn-<n>/`, PixMiniMax from his walk's first pose to it mirrored, through
facing us) at his approved aft end (62.65 m) on the corridor's own picture: the approved walk aft to it (2 px a frame,
14.4 a second, 1 px lower), the turn (10 a second), the walk forward (the frames mirrored). From the strip.
    python docs/part-11-round-3/deck6/r86_turn.py   ->  r86-turn-<n>.gif (2x) and r86-turn.png (both turns, 4x)"""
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
wf = [Image.open(RAW / "walk-1" / f"{i}.png").convert("RGBA") for i in range(8)]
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
FEET = 81                    # (2 px lower than his frames: the user, "Move him 1px lower", then "1 more px down")
put = lambda fr, x: (lambda im: (im.alpha_composite(fr, (round(x) - 48, r.FLOOR - FEET)), im)[1])(crop.copy())
turns = {}
for n in (1, 2):
    tf = [Image.open(RAW / f"turn-{n}" / f"{i}.png").convert("RGBA") for i in range(9)]
    turns[n] = tf
    seq, end = [], round(P(r.AFT_TURN))
    x = end - 2 * 24
    for k in range(24):
        seq.append((put(wf[k % 8], x), 70)); x += 2
    for k in range(1, 9):
        seq.append((put(tf[k], end), 100))
    x = end
    for k in range(1, 30):
        x -= 2; seq.append((put(wf[k % 8].transpose(Image.FLIP_LEFT_RIGHT), x), 70))
    big = [im.convert("RGB").resize((960, im.height * 2), Image.NEAREST) for im, _ in seq]
    big[0].save(HERE / f"r86-turn-{n}.gif", save_all=True, append_images=big[1:], duration=[d for _, d in seq], loop=0)
Z = 4
end = round(P(r.AFT_TURN))
cut = lambda im: im.crop((end - 60, r.FLOOR - 92, end + 80, r.FLOOR + 4))
sheet = Image.new("RGB", (9 * (140 * Z // 2 + 2), 2 * (96 * Z // 2 + 16)), (255, 255, 255))
dd = ImageDraw.Draw(sheet)
for row, n in enumerate((1, 2)):
    for k in range(9):
        sheet.paste(cut(put(turns[n][k], end)).convert("RGB").resize((140 * Z // 2, 96 * Z // 2), Image.NEAREST), (k * (140 * Z // 2 + 2), row * (96 * Z // 2 + 16)))
    dd.text((4, row * (96 * Z // 2 + 16) + 96 * Z // 2 + 2), f"try {n}", fill=(0, 0, 0))
sheet.save(HERE / "r86-turn.png")
