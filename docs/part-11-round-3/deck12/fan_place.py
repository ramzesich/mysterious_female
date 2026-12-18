"""Champs Bar for row 56 as it is: the game's full view, she aft of the fan coming forward, beside him, and forward of him.
Run from tools/: python ../docs/part-11-round-3/deck12/fan_place.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.load_default(22)
b = pt.Browser(stepped=True); shots = []
try:
    b.open("?reset&play&at=shuffle12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1)
    for m in (98.0, 94.2, 90.0):
        b.teleport(exact_x(m), floor_y(12)); b.wait(1.2); b.hold("left", 0.15); b.wait(1.0)
        s = walk.snap(b); v = walk.js(b, "(() => { const v = window.__ship.cameras.main.worldView; return [v.x, v.y, v.width, window.__ship.player.x, window.__ship.player.y]; })()")
        print(m, s.size, v, v[0] / 48 - 10, (v[0] + v[2]) / 48 - 10); shots.append((m, s, v))
finally:
    b.close()
o = Image.new("RGB", (960, 3 * 560)); d = ImageDraw.Draw(o)
for i, (m, s, v) in enumerate(shots):
    o.paste(s.resize((960, round(s.height * 960 / s.width)), Image.NEAREST), (0, i * 560)); d.text((10, i * 560 + 6), f"she is at {v[3]/48-10:.1f} m, the view {v[0]/48-10:.1f} to {(v[0]+v[2])/48-10:.1f} m", fill=(200, 0, 0), font=font)
o.save(Path(__file__).with_name("fan-place.png"))
