"""Item 6: the golfer's wash when out of her way (the user, 2026-12-12: "His wash is too strong (when he has one)"): him with
his back turned (as to a load) at his place's level and at lower ones, from the running game, side by side at 3x:
r6-wash.png.

    python docs/part-11-round-3/deck9/r6_wash.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_golfer_9')"
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?reset&play&at=golfer9", start=None)
    b.wait(0.6)
    b.eval(f"(q => {{ q.phase = 'address'; q.k = -1e9; q.ballState = 'rest'; const p = q.people[0]; p.x = q.home; p.dir = 1; }})({K})")
    b.eval(f"{S}.spawnAt({{x: {X(101.0)}, y: {D9}, route: 'inside'}})")
    b.wait(0.4)
    x = X(103.4)
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({x}, {D9 - 60}); }})()")
    shots.append(("in her way", None))
    b.advance(0.3, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    crop = lambda im: im.crop((int(x - 40 - v[0]), int(D9 - 76 - v[1]), int(x + 40 - v[0]), int(D9 + 4 - v[1])))
    shots[0] = ("in her way", crop(img))
    place = b.eval(f"(p => {S}.highlight.figureLevel(p).k)({K}.people[0])")
    for k in (None, 0.2, 0.12, 0.06):
        b.eval(f"(q => {{ const p = q.people[0]; delete p.washAt; {'delete p.washOwn' if k is None else f'p.washOwn = {k}'}; q.criedUntil = {S}.time.now + 1e9; }})({K})")
        b.advance(0.5, draw=False)
        shots.append((f"{round((place if k is None else k) * 100)}%" + (" (now)" if k is None else ""), crop(walk.snap(b))))
    print("his place's level:", place)
finally:
    b.close()
Z = 3
w, h = shots[0][1].size
sheet = Image.new("RGB", (len(shots) * (w * Z + 6), h * Z + 22), (20, 20, 28))
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(shots):
    sheet.paste(im.resize((w * Z, h * Z), Image.NEAREST), (i * (w * Z + 6), 22))
    d.text((i * (w * Z + 6) + 4, 5), label, fill=(255, 220, 0))
sheet.save(OUT / "r6-wash.png")
