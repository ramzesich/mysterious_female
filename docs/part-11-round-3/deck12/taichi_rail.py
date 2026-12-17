"""The tai chi three at the rail (their backs to us, washed by the deck's own 20%) and in her lane (the pose, full colour), in the running game.
Run from tools/: python ../docs/part-11-round-3/deck12/taichi_rail.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw, ImageFont
H = R / "assets/source/people/taichi-raw"; tmp = H / "tries/placed"; tmp.mkdir(exist_ok=True)
font = ImageFont.load_default(26); AT = (("12AB", 116.5), ("12AC", 119), ("12AD", 121.5)); shots = []
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1)
    lv = walk.js(b, "(() => { const s = window.__ship, p = s.world.people.list.find(q => q.id.startsWith('haz_bird_12')); return s.highlight.figureLevel(p); })()"); print("the deck's wash", lv)
    b.teleport(exact_x(124.6), floor_y(12)); b.wait(1.2); b.hold("left", 0.15); b.wait(1.0)
    b.eval("window.__ship.cameras.main.stopFollow()"); b.eval(f"window.__ship.cameras.main.centerOn({exact_x(120.4)}, {floor_y(12)-29.5})"); b.wait(0.2)
    c = lv["wall"]; wall = ((c >> 16) & 255, (c >> 8) & 255, c & 255); k = lv["k"]
    for kind in ("rail", "pose"):
        b.eval("(window.__previews ?? []).forEach(i => i.destroy()); window.__previews = []; 1")
        for l, m in AT:
            im = Image.open(H / f"{kind}-{l}.png").convert("RGBA")
            if kind == "pose": im = im.transpose(Image.FLIP_LEFT_RIGHT)
            else: im.putdata([(*(round(a * (1 - k) + w * k) for a, w in zip(p[:3], wall)), 255) if p[3] else p for p in im.get_flattened_data()])
            im = im.crop(im.getbbox()); f = tmp / f"{kind}-{l}.png"; im.save(f); walk.add_picture(b, f, 12, m, -1, "8.3", key=f"preview:{kind}-{l}"); b.wait(0.1)
        shots.append((kind, walk.snap(b)))
finally: b.close()
o = Image.new("RGB", (1440, 2 * 560), "white")
for i, (kind, s) in enumerate(shots):
    s = s.convert("RGB").crop((0, 55, 480, 240)).resize((1440, 555), Image.NEAREST); d = ImageDraw.Draw(s)
    d.text((10, 6), "at the rail: she can pass (washed 20%)" if kind == "rail" else "in her lane: she hops them or waits (full colour)", fill=(0, 60, 120), font=font)
    for l, m in AT: d.text(((m - 115.4) * 144 - 30, 60), l, fill=(170, 0, 0), font=font)
    o.paste(s, (0, i * 560))
o.save(Path(__file__).with_name("taichi-rail.png"))
