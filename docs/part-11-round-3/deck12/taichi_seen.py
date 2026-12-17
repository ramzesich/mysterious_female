"""The class seen from elsewhere: the horn's scene as its pan goes over them; from deck 11 under them; the ship closed, from outside.
Run from tools/: python ../docs/part-11-round-3/deck12/taichi_seen.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; shots = []; b = pt.Browser(stepped=True); font = ImageFont.load_default(14)
try:
    b.open("?reset&play&at=funnel&did=bb1,bb5,engineer", start=None); b.wait(1)
    b.eval(f"(w => {{ w.def.swoop = 1000; w.nextAt = Infinity; }})({S}.world.story.funnelWind)")
    b.teleport(walk.js(b, f"{S}.world.story.cordAt.x") + 6, walk.js(b, f"{S}.world.data.funnel.y")); b.wait(0.4)
    b.tap("e"); t = 0; n = 0
    for _ in range(60 * 14):
        b.advance(1 / 60); v = walk.js(b, f"{S}.cameras.main.worldView.centerX")
        if exact_x(115) < v < exact_x(123) and b.state()["mode"] != "play":
            n += 1
            if n % 2: shots.append(("horn", walk.snap(b)))
    print("horn frames", len(shots), b.state()["mode"]); shots = shots[::max(1, len(shots) // 4)][:4]
    b.open("?reset&play&at=pool&did=bb1,bb5,engineer&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1); b.teleport(exact_x(119), floor_y(11)); b.wait(1.5)
    shots.append(("from deck 11", walk.snap(b))); b.tap("o"); b.wait(2.5); shots.append(("from outside", walk.snap(b)))
finally: b.close()
o = Image.new("RGB", (3 * 484, 2 * 274), "white"); d = ImageDraw.Draw(o)
for k, (t, s) in enumerate(shots): o.paste(s, (k % 3 * 484, k // 3 * 274)); d.text((k % 3 * 484 + 4, k // 3 * 274 + 2), t, fill=(180, 0, 0), font=font)
o.save(Path(__file__).with_name("taichi-seen.png"))
