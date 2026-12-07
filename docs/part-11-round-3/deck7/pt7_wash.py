"""Deck 7's play-test, 7: the Arcade's props as built (12%, the sunset 25%) and washed more, toward its own wall. Into pt7-wash*.png.

    python docs/part-11-round-3/deck7/pt7_wash.py"""
import base64
import io
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt
import walk
from build_arcade import PIECES, SRC, wash
from playtest import D7, exact_x as X
S = "window.__ship"
LOOKS = {"hn": (0.24, 0.32), "ho": (0.36, 0.42)}


def data(name, k):
    im = Image.open(SRC / f"{PIECES[name][0]}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    if name == "arcade-sunset":
        ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=(46, 48, 84, 255))
    f = io.BytesIO()
    wash(im, k).save(f, "PNG")
    return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


b = pt.Browser(stepped=True)
try:
    b.open("?play&at=arcade7", start=None)
    for look, (k, sun) in LOOKS.items():
        for n in PIECES:
            b.eval(f"{S}.textures.addBase64('{n}-{look}', {json.dumps(data(n, sun if n == 'arcade-sunset' else k))})")
    pt.wait(0.8)
    ims = [walk.snap(b)]
    print(b.eval(f"(() => {{ window.__a = {{}}; (function f(l) {{ for (const o of l) {{ if (o.list) f(o.list); if (/^arcade-(space|race|claw|sunset)$/.test(o.frame?.name ?? '')) window.__a[o.frame.name] = o; }} }})({S}.children.list); return Object.keys(window.__a).join(); }})()"))
    for look in LOOKS:
        b.eval(f"for (const [n, o] of Object.entries(window.__a)) o.setTexture(n + '-{look}')")
        b.advance(0.05, draw=False)
        img = walk.snap(b)
        img.resize((960, 540), 0).save(HERE / f"pt7-wash-{look}.png")
        ims.append(img)
finally:
    b.close()
o = Image.new("RGB", (960, 310 * 3), "white")
for i, im in enumerate(ims):
    o.paste(im.crop((0, 30, 480, 180)).resize((960, 300), 0), (0, 310 * i))
o.save(HERE / "pt7-wash.png")
