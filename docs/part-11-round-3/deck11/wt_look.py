"""The waitress's two looks beside her in the open bar's picture (nothing built): wt-look.png.    python docs/part-11-round-3/deck11/wt_look.py"""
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
SRC = ROOT / "assets/source/people/barwaitress-raw/tries"
S = "window.__ship"
F = floor_y(11)
NAMES = {"a": "11CF: long trousers", "b": "11CG: shorts"}
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 28)
for n in "ab":
    for d in ("east", "north", "south"):
        im = Image.open(SRC / f"{n}-{d}.png").convert("RGBA")
        print(n, d, im.getchannel("A").point(lambda v: 255 * (v > 127)).getbbox())
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?play&at=bar11&did=bb5", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(204.2)}, y: {F}, route: 'inside'}})")
    b.wait(1.2)
    for n in "ab":
        for d in ("east", "north", "south"):
            im = palettize(Image.open(SRC / f"{n}-{d}.png").convert("RGBA"))
            box = im.getchannel("A").getbbox()
            buf = io.BytesIO(); im.save(buf, "PNG")
            b.eval(f"{S}.textures.addBase64('l:{n}{d}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')")
            b.wait(0.1)
            m = {"east": 205.1, "north": 206.0, "south": 206.9}[d]
            b.eval(f"(() => {{ const s = {S}, i = s.add.image({round(X(m))} - 32, {F + 1 - box[3]}, 'l:{n}{d}').setOrigin(0).setDepth(s.DEPTH.player - 0.1).setVisible(false); s.world.add([i]); ((window.__l ??= {{}}).{n} ??= []).push(i); }})()")
    for n in "ab":
        b.eval(f"Object.entries(window.__l).forEach(([k, l]) => l.forEach(i => i.setVisible(k === '{n}')))")
        b.wait(0.1)
        shots.append(walk.snap(b))
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
finally:
    b.close()
x0 = int(X(203.5) - v[0]); y0 = int(F - 100 - v[1])
out = Image.new("RGB", (1200, 2 * 550), "white")
d = ImageDraw.Draw(out)
for k, (n, im) in enumerate(zip("ab", shots)):
    d.text((10, k * 550 + 6), f"{NAMES[n]}   (Bumbusik, then her from the side, from behind, from the front)", font=font, fill="black")
    out.paste(im.crop((x0, y0, x0 + 200, y0 + 105)).resize((1000 + 200, 630), 0).crop((0, 120, 1200, 630)), (0, k * 550 + 40))
out.save(OUT / "wt-look.png")
