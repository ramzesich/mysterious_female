"""The fans waiting for the Sports Bar, tried in the running game's picture of deck 11's aft lobby (nothing built): the rope and the cheering two out,
the waiting three in, on the palette. fans-place.png.    python docs/part-11-round-3/deck11/fans_place.py"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets/source/people/fans-raw/tries"
S = "window.__ship"
F = floor_y(11)
FOOT = 10032        # the flight up to deck 12, its foot
WHO = (("c-wait", FOOT - 89, F - 101, "s.DEPTH.playerBehind + 0.02"),
       ("a-watch", X(200.6) - 48, F - 78 + 1, "s.DEPTH.props"), ("b-peer", X(201.3) - 48, F - 77 + 1, "s.DEPTH.props"))
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=buffet", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(197.2)}, y: {F}, route: 'inside'}})")
    b.wait(1.2)
    shots = [walk.snap(b)]
    for n, x, y, depth in WHO:
        buf = io.BytesIO()
        palettize(Image.open(SRC / f"{n}.png").convert("RGBA")).save(buf, "PNG")
        data = base64.b64encode(buf.getvalue()).decode()
        b.eval(f"""(() => {{ const s = {S}; s.textures.once('addtexture-w:{n}', () => {{ const i = s.add.image({int(x)}, {int(y)}, 'w:{n}').setOrigin(0).setDepth({depth}); s.world.add([i]); }});
            s.textures.addBase64('w:{n}', 'data:image/png;base64,{data}'); }})()""")
    b.wait(0.5)
    hid = b.eval(f"""(() => {{ const s = {S}; s.progress.blockDrawings.filter(d => d.id === 'fans').forEach(d => d.items.forEach(i => i.setAlpha(0)));
        const near = s.world.people.list.filter(p => p.sprite && Math.abs(p.sprite.y - {F}) < 8 && [{X(199.75)}, {X(200.55)}].some(x => Math.abs(p.sprite.x - x) < 6));
        near.forEach(p => p.sprite.setAlpha(0)); return near.length; }})()""")
    print("fans hidden:", hid)
    b.wait(0.1)
    shots.append(walk.snap(b))
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
out = Image.new("RGB", (1440, 2 * 560), "white")
d = ImageDraw.Draw(out)
for i, (im, t) in enumerate(zip(shots, ("NOW", "WAITING (before the bar opens)"))):
    d.text((10, i * 560 + 8), t, font=font, fill="black")
    out.paste(im.crop((0, 20, 480, 190)).resize((1440, 510), 0), (0, i * 560 + 46))
out.save(OUT / "fans-place.png")
