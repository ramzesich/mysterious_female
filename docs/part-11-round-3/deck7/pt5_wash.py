"""Deck 7's play-test, 5: the auction's easel and crates at their own colours, 12% and 20%, in the running game. Into pt5-wash*.png.

    python docs/part-11-round-3/deck7/pt5_wash.py"""
import base64
import io
import json
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt
import walk
from build_ship_art import muted
from playtest import D7, exact_x as X
S = "window.__ship"


def data(p, k):
    im = Image.open(p).convert("RGBA")
    im = muted(im.crop(im.getbbox()), k)
    f = io.BytesIO()
    im.save(f, "PNG")
    return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


SRC = {"easel-whale": ROOT / "assets/source/ship/easel-whale/frame_0.png", "auction-crates": ROOT / "assets/ship/auction-crates.png"}
o = Image.new("RGB", (560 * 3 + 20, 400), "white")
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=auction7", start=None)
    for k in (12, 20):
        for n, p in SRC.items():
            b.eval(f"{S}.textures.addBase64('{n}-{k}', {json.dumps(data(p, k / 100))})")
    b.teleport(X(104.6) - 48, D7)
    pt.wait(0.8)
    b.eval(f"window.__e = {{}}; (function f(l) {{ for (const o of l) {{ if (o.list) f(o.list); for (const n of ['easel-whale', 'auction-crates']) if (o.frame?.name === n || o.texture?.key === n) window.__e[n] = o; }} }})({S}.children.list)")
    print(b.eval("Object.entries(window.__e).map(([n, o]) => n + ' ' + [o.x, o.y, o.originX, o.originY, o.width, o.height]).join('; ')"))
    for i, k in enumerate((0, 12, 20)):
        if k:
            b.eval(f"for (const [n, o] of Object.entries(window.__e)) o.setTexture(n + '-{k}')")
        b.advance(0.1, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        img.resize((960, 540), 0).save(HERE / f"pt5-wash-{k}.png")
        x, y = int(X(105.2) - v[0]), int(D7 - v[1])
        o.paste(img.crop((x - 70, y - 90, x + 70, y + 10)).resize((560, 400), 0), (570 * i, 0))
finally:
    b.close()
o.save(HERE / "pt5-wash.png")
