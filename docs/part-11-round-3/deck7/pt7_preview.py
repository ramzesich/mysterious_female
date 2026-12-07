"""Deck 7's play-test, 7: the Arcade made over, two murals, in the running game (pictures laid in by the page, nothing built): the full
view of each, the old one over them. Into pt7-preview-<look>.png and pt7-preview.png.

    python docs/part-11-round-3/deck7/pt7_preview.py"""
import base64
import io
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
S = "window.__ship"
T = ROOT / "assets/source/arcade/tries"
WALL = (0x1d, 0x1f, 0x3a)
# what, m, px up, wash
PIECES = [("cab-pink-7", 187.0, 0, 0.12), ("cab-race-11", 187.95, 0, 0.12), ("claw-7", 190.9, 0, 0.12)]
LOOKS = {"sun": ("mural-sun", 191.65, 68, 0.25)}        # (HJ, the user's, made smaller)
TOP = {"mural-sun": 0}


def pic(n, k, mural=False):
    im = Image.open((T.parent if n == "mural-sun" else T) / f"{n}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    if mural:
        im = im.crop((0, TOP[n], im.width, im.height))
        ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=(46, 48, 84, 255))
    a = np.array(im).astype(float)
    a[..., :3] = np.round(a[..., :3] + (np.array(WALL) - a[..., :3]) * k)
    f = io.BytesIO()
    Image.fromarray(a.astype("uint8")).save(f, "PNG")
    return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=deck7", start=None)
    for n, m, up, k in PIECES + list(LOOKS.values()):
        b.eval(f"{S}.textures.addBase64('a-{n}', {json.dumps(pic(n, k, n.startswith('mural')))})")
    b.teleport(X(192.6), D7)
    pt.wait(0.8)
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(190)}, {D7 - 60}); }})()")
    b.advance(0.1, draw=False)
    ims = [walk.snap(b)]
    print(b.eval(f"(() => {{ let o2 = []; (function f(l) {{ for (const o of l) {{ if (o.list) f(o.list); if (/^(arcade-cabinet|claw-machine|pinball)/.test(o.frame?.name ?? '') && o.x > {X(186)} && o.x < {X(195)} && Math.abs(o.y - {D7}) < 4) {{ o2.push([o.frame.name, o.depth]); window.__dep = o.depth; window.__par = o.parentContainer; o.setAlpha(0); }} }} }})({S}.children.list); return JSON.stringify(o2); }})()"))
    b.eval(f"window.__put = (n, x, y, dd) => {{ const i = {S}.add.image(Math.round(x), y, 'a-' + n).setOrigin(.5, 1).setDepth(window.__dep - dd); {S}.worldLayer.add(i); return i; }}")
    for n, m, up, k in PIECES:
        b.eval(f"window.__put('{n}', {X(m)}, {D7} - {up}, 0)")
    b.eval(f"(p => {{ p.x = {round(X(187.0))}; p.sprite.x = p.x; }})({S}.world.people.byId.amb_teen)")
    for look, (n, m, up, k) in LOOKS.items():
        b.eval(f"window.__m?.destroy(); window.__m = window.__put('{n}', {X(m)}, {D7} - {up}, 0.05)")
        b.advance(0.1, draw=False)
        img = walk.snap(b)
        img.resize((960, 540), 0).save(HERE / f"pt7-preview-{look}.png")
        ims.append(img)
finally:
    b.close()
o = Image.new("RGB", (960, 310 * len(ims)), "white")
for i, im in enumerate(ims):
    o.paste(im.crop((0, 65, 480, 215)).resize((960, 300), 0), (0, 310 * i))
o.save(HERE / "pt7-preview.png")
