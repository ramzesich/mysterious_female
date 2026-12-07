"""Deck 7's play-test, 5: the three easels' new versions in the running game (textures swapped in the page, nothing built):
the whole view of each and a 4x close-up. Into pt5-preview*.png.

    python docs/part-11-round-3/deck7/pt5_preview.py"""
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
from build_ship_art import muted, MUTE_W20
from playtest import D7, exact_x as X
S = "window.__ship"
TRIES = ROOT / "assets/source/things/tries/easels/tries"
SPOTS = ((104.6, 102.9, "whale", False), (132.4, 131.2, "captain", True), (147.4, 146.0, "sunset", True))


def data(name, wash):
    im = Image.open(TRIES / f"{name}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    if wash:
        im = muted(im, MUTE_W20)
    f = io.BytesIO()
    im.save(f, "PNG")
    return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=gallery7", start=None)
    for m, her, name, wash in SPOTS:
        b.eval(f"{S}.textures.addBase64('try-{name}', {json.dumps(data(name, wash))})")
    pt.wait(0.5)
    for m, her, name, wash in SPOTS:
        n = b.eval(f"(() => {{ let n = 0; (function f(l) {{ for (const o of l) {{ if (o.list) f(o.list); if (/^easel-painting/.test(o.frame?.name ?? '') && Math.abs(o.x - {X(m)}) < 30 && Math.abs(o.y - {D7}) < 90) {{ window.__o = [o.x, o.y, o.originX, o.originY, o.frame.name]; const cx = o.x - (o.originX - .5) * 36, by = o.y + (1 - o.originY) * 61; o.setTexture('try-{name}').setOrigin(.5, 1); o.x = cx; o.y = by; n++; }} }} }})({S}.children.list); return n + ' ' + JSON.stringify(window.__o); }})()")
        print(name, n)
        b.teleport(X(her), D7)
        pt.wait(0.8)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(m)}, {D7 - 70}); }})()")
        b.advance(0.2, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        img.resize((960, 540), 0).save(HERE / f"pt5-preview-{name}.png")
        x, y = int(X(m) - v[0]), int(D7 - v[1])
        img.crop((x - 70, y - 90, x + 70, y + 10)).resize((560, 400), 0).save(HERE / f"pt5-preview-{name}-4x.png")
        b.eval(f"{S}.cameras.main.startFollow({S}.player)")
finally:
    b.close()
o = Image.new("RGB", (560 * 3 + 20, 400), "white")
for i, s in enumerate(SPOTS):
    o.paste(Image.open(HERE / f"pt5-preview-{s[2]}-4x.png"), (570 * i, 0))
o.save(HERE / "pt5-preview.png")
