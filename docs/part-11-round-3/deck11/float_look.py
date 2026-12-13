"""A tangerine thrown into a pool, as the game has it: thrown with real keys from the rim, then its place and picture, 8x.
Into docs/part-11-round-3/deck11/float-<tag>.png.

    python docs/part-11-round-3/deck11/float_look.py TAG"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
tag = sys.argv[1]
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?reset&play&cards=all&tangerines=infinite", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    for deck, m, key in ((11, 117.9, "right"), (11, 141.0, "left"), (12, 65.2, "left")):
        F = floor_y(deck)
        b.eval(f"{S}.spawnAt({{x: {X(m)}, y: {F}, route: 'inside'}})")
        b.wait(0.6)
        b.hold([key], 0.05)
        b.tap("f")
        b.wait(2.5)
        print(deck, m, walk.js(b, f"{S}.loose.all.map(t => [t.img.x / 48 - 10, t.img.y, t.img.depth, t.floating, t.resting])"), walk.js(b, f"{S}.pools.map(p => [p.x0 / 48 - 10, p.y, p.bottom, p.foot, p.deck])"))
        at = walk.js(b, f"(t => t && [t.img.x, t.img.y])({S}.loose.all.filter(t => t.floating).pop())")
        if not at:
            continue
        for k in range(4):
            img = walk.snap(b)
            v = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            cx, cy = round(at[0] - v[0]), round(at[1] - v[1])
            shots.append(img.crop((cx - 22, cy - 14, cx + 22, cy + 16)))
            b.wait(0.3)
        b.eval(f"[...{S}.loose.all].forEach(t => {S}.loose.remove(t))")
finally:
    b.close()
Z = 8
s = Image.new("RGB", (4 * (44 * Z + 4), -(-len(shots) // 4) * (30 * Z + 4)), (20, 20, 28))
for i, c in enumerate(shots):
    s.paste(c.resize((44 * Z, 30 * Z), Image.NEAREST), (i % 4 * (44 * Z + 4), i // 4 * (30 * Z + 4)))
s.save(OUT / f"float-{tag}.png")
