"""Rows 85 and 86's rough: his round's aft end enlarged 3x (arriving, turning, turned: the duvet's end against the
glass door's frame) and the pillows by his open door, from `r86_rough.py`'s own drawing. -> r86-rough-ends.png"""
import json
import sys
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import walk  # noqa: E402

spec = importlib.util.spec_from_file_location("r", HERE / "r86_rough.py"); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
base = Image.open(walk.OUT / "r86-strip.png").convert("RGB")
x0 = walk.x_of(r.M0); a = walk.x_of(r.DOOR) - x0 - 240
crop = base.crop((a, 0, a + 480, base.height)); P = lambda m: round(walk.x_of(m) - x0 - a)
atlas = Image.open(r.ROOT / "assets/ship/ship.png").convert("RGBA")
g = json.loads((r.ROOT / "assets/ship/ship.json").read_text(encoding="utf8"))["frames"]["door-cabin-ajar-bg"]["frame"]
aj = atlas.crop((g["x"], g["y"], g["x"] + g["w"], g["y"] + g["h"])); crop.paste(aj, (P(r.DOOR) - aj.width // 2, r.FLOOR - aj.height), aj)
wall = base.getpixel((walk.x_of(r.DOOR - 1.6) - x0, r.FLOOR - 70))
D = ImageDraw.Draw(crop); wsh = lambda c: tuple(int(v * 0.8 + wc * 0.2) for v, wc in zip(c, wall)); px = P(r.DOOR) - 36
r.pillows(D, px, wsh)
shots = []
for t, lab in [(r.LEG - 0.4, "aft, arriving"), (r.LEG + 0.3, "aft, turning"), (r.LEG + r.TURN + 0.05, "aft, turned: the cloth's end 6 px short of the glass")]:
    fr = crop.copy(); d = ImageDraw.Draw(fr); m, f = r.where(t); r.walker(d, P(m), f, wall, k=t)
    box = (P(r.DOOR) - 75, r.FLOOR - 80, P(r.DOOR) + 160, r.FLOOR + 6)
    z = fr.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
    ImageDraw.Draw(z).text((4, 4), lab, fill=(0, 0, 0)); shots.append(z)
w, h = shots[0].size
out = Image.new("RGB", (w, len(shots) * (h + 6)), (255, 255, 255))
for n, z in enumerate(shots): out.paste(z, (0, n * (h + 6)))
out.save(HERE / "r86-rough-ends.png")
