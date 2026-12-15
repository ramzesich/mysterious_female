"""Bumbusik sat down after the sauna's steam (17), before and now (1 px lower): steam-sit.png"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S, F = "window.__ship", pt.floor_y(11); P = f"{S}.world.movers.find(m => m.constructor.name === 'Steam').pic"
b = pt.Browser(stepped=True); out = {}
try:
    for name, undo in (("before", True), ("now", False)):
        b.open("?play&at=steam11", start=None); b.wait(0.3)
        if undo: b.eval(f"{S}.seated = () => {{}}")
        b.teleport(pt.exact_x(51.5), F); n = 0; ys = []; seen = set()
        while n < 1500:
            b.advance(1 / 60, draw=False); n += 1
            q = b.eval(f"{P} ? [{P}.anims.currentAnim?.key, {P}.anims.currentFrame?.index, {P}.y, {P}.x] : null")
            if q: seen.add((q[0], q[1]))
            if q and q[0] == "gags-steam-swoon":
                if not ys or ys[-1] != (q[1], q[2]): ys.append((q[1], q[2]))
                if q[1] == 8 or q[1] == 9: break
        print(sorted(map(str, seen)), b.eval(f"{S}.lastMishap"), b.state()["x"] / 48 - 10)
        b.wait(0.2); im = walk.snap(b).convert("RGB"); v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        x, y = round(q[3] - v[0]), round(F - v[1]); out[name] = im.crop((x - 40, y - 50, x + 40, y + 10)); print(name, ys)
finally:
    b.close()
f = ImageFont.truetype("arialbd.ttf", 22); o = Image.new("RGB", (1284, 480))
for k, (n, c) in enumerate(out.items()):
    c = c.resize((640, 480), 0); ImageDraw.Draw(c).text((10, 8), n, font=f, fill="#fff2d8"); o.paste(c, (k * 644, 0))
o.save(Path(__file__).resolve().parent / "steam-sit.png")
