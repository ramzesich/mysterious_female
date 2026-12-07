"""Deck 7's play-test, 6: the cat's portrait, four looks in the running game at the gallery's 20%, the old easel behind it taken
out (textures swapped in the page, nothing built). Into pt6-preview*.png.

    python docs/part-11-round-3/deck7/pt6_preview.py"""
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
TRIES = ROOT / "assets/source/things/tries/cat-portrait/tries"
NAMES = ("noble", "pearl", "napoleon", "noir")


def data(name):
    im = Image.open(TRIES / f"{name}.png").convert("RGBA")
    im = muted(im.crop(im.getbbox()), 0.2)
    f = io.BytesIO()
    im.save(f, "PNG")
    return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


o = Image.new("RGB", (570 * 2 - 10, 410 * 2 - 10), "white")
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=gallery7", start=None)
    for n in NAMES:
        b.eval(f"{S}.textures.addBase64('try-{n}', {json.dumps(data(n))})")
    b.teleport(X(140) + 42, D7)
    pt.wait(0.8)
    print(b.eval(f"(() => {{ window.__c = null; (function f(l) {{ for (const o of l) {{ if (o.list) f(o.list); if (/^easel-painting/.test(o.frame?.name ?? '') && Math.abs(o.x - {X(140)}) < 30) o.setAlpha(0); if (o.texture?.key === 'easel-cat') window.__c = o; }} }})({S}.children.list); const c = window.__c; return [c.x, c.y, c.originX, c.originY, c.depth]; }})()"))
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(140)}, {D7 - 70}); }})()")
    for i, n in enumerate(NAMES):
        b.eval(f"window.__c.setTexture('try-{n}')")
        b.advance(0.05, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        img.resize((960, 540), 0).save(HERE / f"pt6-preview-{n}.png")
        x, y = int(X(140) - v[0]), int(D7 - v[1])
        o.paste(img.crop((x - 70, y - 90, x + 70, y + 10)).resize((560, 400), 0), (570 * (i % 2), 410 * (i // 2)))
finally:
    b.close()
o.save(HERE / "pt6-preview.png")
