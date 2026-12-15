"""How strong the Sports Bar's colours are beside other rooms of the ship (chroma, Lab), and its calmer versions: sb-tone.png.
    python docs/part-11-round-3/deck11/sb_tone.py"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import numpy as np  # noqa: E402
from PIL import Image, ImageCms, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
BAR = ROOT / "assets/source/ship/sports-bar/tries"
FANS = ROOT / "assets/source/people/fans-raw/clips"
S = "window.__ship"
F = floor_y(11)
LAB = ImageCms.buildTransform(ImageCms.createProfile("sRGB"), ImageCms.createProfile("LAB"), "RGB", "LAB")


def chroma(im):
    ab = np.asarray(ImageCms.applyTransform(im.convert("RGB"), LAB)).view(np.int8)[..., 1:].astype(float)
    c = np.hypot(ab[..., 0], ab[..., 1])
    return round(float(c.mean()), 1), round(float(np.percentile(c, 90)), 1)


def tone(im, sat, wash):
    a = np.asarray(im.convert("RGB")).astype(float)
    y = (a @ np.array([0.299, 0.587, 0.114]))[..., None]
    a = y + (a - y) * sat
    wall = np.median(a[40:80, 2:30].reshape(-1, 3), axis=0)
    a = a * (1 - wash) + wall * wash
    return Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8))


TONES = (("AS SHOWN BEFORE", 1, 0), ("11CC: colours 25% weaker", 0.75, 0), ("11CD: colours 35% weaker, washed 12%", 0.65, 0.12), ("11CE: colours 45% weaker, washed 20%", 0.55, 0.20))
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 24)
b = pt.Browser(stepped=True)
shots = {}


def texture(key, im):
    buf = io.BytesIO(); im.save(buf, "PNG")
    b.eval(f"{S}.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')")


try:
    b.open("?reset&play&at=buffet", start=None)
    b.wait(1.0)
    for name, deck, m in (("Library, deck 6", 6, 170), ("Windjammer, deck 6", 6, 143), ("Magnum's, deck 7", 7, 121), ("the cafe, deck 11", 11, 176), ("aft lobby, deck 11", 11, 197)):
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.startFollow(s.player); s.spawnAt({{x: {X(m)}, y: {floor_y(deck)}, route: 'inside'}}); }})()")
        b.wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(m)}, {floor_y(deck) - 60}); }})()")
        b.wait(0.1)
        im = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        y1 = int(floor_y(deck) - v[1]); x0 = int(X(m - 3.5) - v[0])
        print(f"{name}: chroma mean, strongest tenth", chroma(im.crop((max(0, x0), y1 - 120, min(480, x0 + 336), y1))))
    for state, extra in (("closed", ""), ("open", "&regions=1,2,3,4,5,6,7,8")):
        src = Image.open(BAR / f"{state}.png").convert("RGB").crop((7, 0, 372, 128))
        for t, s, w in TONES:
            print(state, t, chroma(tone(src, s, w).crop((0, 8, 365, 128))))
        b.open("?reset&play&at=buffet" + extra, start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(203.2)}, y: {F}, route: 'inside'}})")
        b.wait(1.2)
        for k, (t, s, w) in enumerate(TONES):
            texture(f"bar{k}", tone(src, s, w))
        b.wait(0.4)
        d = "s.DEPTH.props + 0.01" if state == "closed" else "3.11"
        b.eval(f"(() => {{ const s = {S}; window.__bar = s.add.image({int(X(202)) + 7}, {F - 128}, 'bar0').setOrigin(0).setDepth({d}); s.world.add([window.__bar]); }})()")
        if state == "closed":
            for n, x, y in (("a", X(200.6) - 48, F - 77), ("b", X(201.3) - 48, F - 76)):
                texture("w" + n, palettize(Image.open(FANS / n / "0.png").convert("RGBA"))); b.wait(0.2)
                b.eval(f"(() => {{ const s = {S}; s.world.add([s.add.image({int(x)}, {int(y)}, 'w{n}').setOrigin(0).setDepth(s.DEPTH.props)]); }})()")
            b.eval(f"{S}.world.people.list.filter(p => p.sprite && Math.abs(p.sprite.y - {F}) < 8 && p.sprite.x > {X(199)} && p.sprite.x < {X(202)}).forEach(p => p.sprite.setAlpha(0))")
        else:
            b.eval(f"{S}.world.people.list.filter(p => p.sprite && Math.abs(p.sprite.x - {X(208.5)}) < 4 && Math.abs(p.sprite.y - {F}) < 8).forEach(p => p.sprite.x = {X(207.5)})")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(205.1)}, {F - 60}); }})()")
        for k in range(len(TONES)):
            b.eval(f"window.__bar.setTexture('bar{k}')")
            b.wait(0.1)
            shots[state, k] = walk.snap(b)
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
W, H = 480 * 2, 150 * 2
out = Image.new("RGB", (2 * W + 10, len(TONES) * (H + 36)), "white")
d = ImageDraw.Draw(out)
for k, (t, *_ ) in enumerate(TONES):
    for c, state in enumerate(("closed", "open")):
        d.text((c * (W + 10) + 8, k * (H + 36) + 4), f"{t}, {state}", font=font, fill="black")
        out.paste(shots[state, k].crop((0, 64, 480, 214)).resize((W, H), 0), (c * (W + 10), k * (H + 36) + 34))
out.save(OUT / "sb-tone.png")
for k in (1, 2, 3):
    for state in ("closed", "open"):
        shots[state, k].resize((1440, 810), 0).save(OUT / f"sb-tone-{('', '11CC', '11CD', '11CE')[k]}-{state}.png")
