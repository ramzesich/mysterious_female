"""The waitress with her mugs, three ways, beside Bumbusik in the closed bar (nothing built): wt-carry.png.    python docs/part-11-round-3/deck11/wt_carry.py"""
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
WHO = (("carry-1", 205.0, "11CO"), ("carry-2", 206.1, "11CP"), ("carry-3", 207.2, "11CQ"))
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30)
raw = Image.new("RGB", (3 * 480, 560), (214, 214, 222))
for k, (n, _, t) in enumerate(WHO):
    im = Image.open(SRC / f"{n}.png").convert("RGBA"); print(n, im.size, im.getchannel("A").point(lambda v: 255 * (v > 127)).getbbox())
    c = im.crop((28, 20, 88, 88)).resize((480, 544), 0); raw.paste(c, (k * 480, 10), c)
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=bar11&did=bb5", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(203.9)}, y: {F}, route: 'inside'}})")
    b.wait(1.2)
    for n, m, _ in WHO:
        im = palettize(Image.open(SRC / f"{n}.png").convert("RGBA")); box = im.getchannel("A").getbbox()
        buf = io.BytesIO(); im.save(buf, "PNG")
        b.eval(f"{S}.textures.addBase64('{n}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')"); b.wait(0.15)
        b.eval(f"(() => {{ const s = {S}; s.world.add([s.add.image({round(X(m)) - 46}, {F + 1 - box[3]}, '{n}').setOrigin(0).setDepth(s.DEPTH.player - 0.1)]); }})()")
    b.wait(0.1)
    im = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
finally:
    b.close()
x0, y0 = int(X(203.2) - v[0]), int(F - 82 - v[1])
shot = im.crop((x0, y0, x0 + 240, y0 + 88)).resize((1440, 528), 0)
out = Image.new("RGB", (1440, 46 + 528 + 10 + 560), "white")
d = ImageDraw.Draw(out)
for _, m, t in WHO:
    d.text(((X(m) - X(203.2)) * 6 - 30, 6), t, font=font, fill="black")
out.paste(shot, (0, 46)); out.paste(raw, (0, 584))
for k, (_, _, t) in enumerate(WHO):
    d.text((k * 480 + 12, 594), t + ", closer", font=font, fill="black")
out.save(OUT / "wt-carry.png")
