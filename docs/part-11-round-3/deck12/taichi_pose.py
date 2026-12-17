"""The tai chi three (12AB, 12AC, 12AD) in their pose in the running game where they will be, she coming from aft.
Run from tools/: python ../docs/part-11-round-3/deck12/taichi_looks.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw, ImageFont
T = R / "assets/source/people/taichi-raw/tries"; tmp = T / "placed"; tmp.mkdir(exist_ok=True)
font = ImageFont.load_default(26)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1)
    b.teleport(exact_x(124.6), floor_y(12)); b.wait(1.2); b.hold("left", 0.15); b.wait(1.0)
    b.eval("window.__ship.cameras.main.stopFollow()"); b.eval(f"window.__ship.cameras.main.centerOn({exact_x(120.4)}, {floor_y(12)-29.5})"); b.wait(0.2)
    d = walk.js(b, "window.__ship.DEPTH.props"); print("depth", d)
    for l, m in (("12AB", 116.5), ("12AC", 119), ("12AD", 121.5)):
        im = Image.open(T.parent / f"pose-{l}.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT); im = im.crop(im.getbbox()); f = tmp / f"{l}.png"; im.save(f)
        walk.add_picture(b, f, 12, m, -1, str(d + 0.3)); b.wait(0.1)
    s = walk.snap(b)
finally:
    b.close()
s.save(Path(__file__).with_name("taichi-pose-1x.png"))
s = s.resize((s.width * 3, s.height * 3), Image.NEAREST); d = ImageDraw.Draw(s)
for l, m in (("12AB", 116.5), ("12AC", 119), ("12AD", 121.5)): d.text(((m - 115.4) * 144 - 30, 160), l, fill=(170, 0, 0), font=font)
s.save(Path(__file__).with_name("taichi-pose.png"))
