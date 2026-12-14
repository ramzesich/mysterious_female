"""Topsiders' bar taller (the user, 2026-12-14), tried in the running game: rows said over in the posts, so many px; the barman moved aft out of its far
post. cocktail/../bar-tall.png"""
import sys, io, base64
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
import json
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
D = json.load(open(ROOT / "assets/ship/ship.json", encoding="utf8"))["frames"]["pool-bar-w20"]["frame"]
bar = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA").crop((D["x"], D["y"], D["x"] + D["w"], D["y"] + D["h"]))


def tall(n, at=20):
    out = Image.new("RGBA", (bar.width, bar.height + n), (0, 0, 0, 0))
    out.paste(bar.crop((0, 0, bar.width, at)), (0, 0))
    for k in range(n): out.paste(bar.crop((0, at - 2 + k % 4, bar.width, at - 1 + k % 4)), (0, at + k))
    out.paste(bar.crop((0, at, bar.width, bar.height)), (0, at + n))
    return out


if __name__ == "__main__":
    F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
    b = begin(); cells = []
    try:
        w = region8(b)
        at(w, 11, 153.4, "right")
        cells.append(("now", walk.snap(b)))
        b.eval(f"(() => {{ const s = {S}; window.__bar = s.worldLayer.list.concat(s.children.list).find(o => o.frame?.name === 'pool-bar-w20'); }})()")
        for n, dx, let in ((20, 6, "11X"), (24, 6, "11Y")):
            im = tall(n); o = io.BytesIO(); im.save(o, "PNG"); key = f"bar{n}"
            b.eval(f"new Promise(d => {{ const s = {S}; s.textures.once('addtexture-{key}', d); s.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(o.getvalue()).decode()}'); }})", settle=True)
            b.eval(f"window.__bar.setTexture('{key}'); {W}.people.byId.amb_barman_top.sprite.x = {W}.people.byId.amb_barman_top.x + {dx}")
            b.wait(0.4); cells.append((let, walk.snap(b)))
    finally:
        b.close()
    k = 4; s = Image.new("RGB", (3 * 150 * k + 16, 110 * k), (20, 20, 28))
    for i, (t, im) in enumerate(cells):
        c = im.crop((280, 62, 430, 172)).resize((150 * k, 110 * k), 0); ImageDraw.Draw(c).text((8, 4), t, font=F, fill=(20, 20, 40)); s.paste(c, (i * (150 * k + 8), 0))
    s.save(OUT.parent / "bar-tall.png")
