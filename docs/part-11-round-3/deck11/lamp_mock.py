"""L8 tried in the running game (nothing placed): the white crew door just inside the spa's glass door, the things on the floor moved up: lamp-mock.png"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11)
MOVE = {"gym-bottle-lt": (70.3, 70.36), "yoga-mat-lt": (70.8, 70.74), "medicine-ball-lt": (71.3, 71.16), "dumbbells-lt": (71.9, 71.64), "kettlebell-lt": (72.4, 72.08), "water-dispenser-lt": (73.0, 72.54)}
b = pt.Browser(stepped=True); pics = []
try:
    b.open("?reset&play&at=gym&did=bb1,bb2,bb3,bb4,bb5,horn,wedding,cake_done,party_chapel&cards=all", start=None); b.wait(0.5)
    b.teleport(pt.exact_x(74.9), Y); b.tap("left", 0.05); b.wait(2.0)
    pics.append(("now", walk.snap(b).convert("RGB")))
    for f, (a, c) in MOVE.items():
        print(f, b.eval(f"{S}.worldLayer.list.filter(o => o.frame?.name === '{f}' && Math.abs(o.x - {pt.exact_x(a)}) < 12).map(o => {{ o.x += {round((c - a) * 48)}; return [o.x, o.displayWidth]; }})"))
    n = b.eval(f"(() => {{ const s = {S}, n = s.worldLayer.list.length; s.addCheckpoint('cp_try', {round(pt.exact_x(73.28))}, {Y}); return [n, s.worldLayer.list.length, s.checkpoints.at(-1).door.displayWidth]; }})()"); print(n)
    b.wait(0.3); pics.append(("11DV, not lit", walk.snap(b).convert("RGB")))
    print(pt.walk_to(b, 11, 72.6, limit=10), b.eval(f"{S}.save.lastCheckpoint")); b.wait(1.5)
    pics.append(("11DV, lit as she passes", walk.snap(b).convert("RGB"))); print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
f = ImageFont.truetype("arialbd.ttf", 22); o = Image.new("RGB", (960, 3 * 366))
for k, (t, p) in enumerate(pics):
    p = p.resize((960, 540), 0).crop((0, 60, 960, 420)); d = ImageDraw.Draw(p); d.rectangle((0, 0, d.textlength(t, font=f) + 16, 32), fill="white"); d.text((8, 3), t, fill="black", font=f); o.paste(p, (0, 366 * k))
o.save(Path(__file__).resolve().parent / "lamp-mock.png")
