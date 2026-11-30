"""The breakfasts' and the papers' doors opening a little as the hand takes the tray or the paper in (the user,
2026-11-30): deck 5 forward in the running game, she hidden and kept safe beside the rounds so that they run; every time a
corridor door is ajar, frames from the renderer's snapshot round that door, laid out on a sheet."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import playtest as pt
import walk
from playtest import exact_x as x_of, floor_y
from PIL import Image, ImageDraw

OUT = Path(__file__).parent / "hand"
OUT.mkdir(exist_ok=True)
S = walk.S
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?play&at=deck5&cards=all", start=None)
    b.wait(1.0)
    fy = floor_y(5)
    b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.safeUntil = 1e12; s.spawnAt({{x: {x_of(50)}, y: {fy}, route: 'inside'}}); }})()")
    b.wait(0.5)
    last = None
    for step in range(1400):
        b.advance(0.05)
        at = b.eval(f"(() => {{ const d = ({S}.cabinDoorsDrawn || []).find(c => c.img && c.img.frame.name.includes('ajar')); return d ? d.x : null; }})()")
        if at is not None:
            b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; c.stopFollow(); c.centerOn({at}, {fy - 65}); }})()")
            img = walk.snap(b)
            sx = walk.js(b, f"{S}.cameras.main.worldView.x")
            sy = walk.js(b, f"{S}.cameras.main.worldView.y")
            cx, cy = round(at - sx), round(fy - sy)
            shots.append((step, round((at - 480) / 48, 1), img.crop((cx - 60, cy - 90, cx + 60, cy + 6))))
            last = step
        elif last is not None and step - last > 2:
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.startFollow(s.player); }})()")
            last = None
        if len({m for _, m, _ in shots}) >= 3 and last is None:
            break
finally:
    b.close()
print(len(shots), "frames at", sorted({m for _, m, _ in shots}))
w, h = 120, 96
cols = 8
sheet = Image.new("RGB", (cols * w * 2, ((len(shots) + cols - 1) // cols) * (h * 2 + 12)), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for i, (step, m, im) in enumerate(shots):
    x, y = (i % cols) * w * 2, (i // cols) * (h * 2 + 12)
    sheet.paste(im.resize((w * 2, h * 2), Image.NEAREST), (x, y + 12))
    d.text((x + 2, y), f"{m} m  t {step * 0.05:.2f}", fill=(200, 0, 0))
sheet.save(OUT / "hand-sheet.png")
print(OUT / "hand-sheet.png")
