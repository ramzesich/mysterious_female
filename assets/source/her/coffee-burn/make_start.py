"""Her burnt gag at the coffee station (the user, 2026-12-06: "she drops the cup, it shatters, she is burnt gag,
respawn"; the gag agreed: the coffee over the rim onto her hand, she jerks back, the cup falls and breaks, she shakes her
hand and blows on her fingers): the start picture for her clip. The game's own frame of the moment (the renderer's
snapshot halved, exact game px): she crouched under the left urn's tap facing east (her sheet's way), the user's cup at
her fists, as the pour has her (`spot-her.png`); the same frame with her and the cup hidden (`spot-bare.png`); she and
the cup cut out by what differs, kept to her sheet's and the cup's colours, the largest piece; cut to the 128 x 128 `BOX`
(the floor on row 112), and laid on a green copy of the spot (its lightness kept, so the shapes stay) for cutting her
out by colour after. Writes set.png, set-green.png, start.png, start-green.png, place.json."""
import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402

S, W = "window.__ship", "window.__ship.world"


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)


def green(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    l = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    return Image.fromarray(np.stack([l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255], -1).astype(np.uint8))


b = pt.Browser(stepped=True)
b.open("?play&at=diner&regions=8")
pt.wait(0.4)
mid, floor = b.eval(f"(t => [t.x, t.y])({W}.things.find(t => t.id === 'src_coffee'))")
pt.hold_until(b, "left", lambda s: s["x"] <= mid - 30, 8)       # (past the station's forward end, then back onto it: facing east)
pt.hold_until(b, "right", lambda s: s["x"] >= mid - 26, 3)
b.key("e", True)
pt.wait_js(b, f"{W}.story.pour && {W}.story.pour.ready", 4)
b.eval(f"{W}.story.pour.ready = false")                           # (held there: no filling, no meter)
b.key("e", False)
pt.wait(0.1)
assert not b.eval(f"{S}.player.flipX"), "she should face east"
her = snap(b)
cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
px, py = b.eval(f"[{S}.player.x, {S}.player.y]")
b.eval(f"{S}.player.setVisible(false); {W}.carryBox.items.forEach(i => i.setAlpha(0)); {W}.story.coffeeMeter.setVisible(false)")
bare = snap(b)
b.eval(f"{W}.carryBox.update = () => {{}}")
H, B = np.asarray(her).astype(int), np.asarray(bare).astype(int)
sheet = np.asarray(Image.open(ROOT / "assets/sprites/her.png").convert("RGBA"))
cup = np.asarray(Image.open(ROOT / "assets/sprites/things.png").convert("RGBA"))
cols = {tuple(c) for c in sheet[sheet[..., 3] > 0][:, :3].tolist()} | {tuple(c) for c in cup[cup[..., 3] > 0][:, :3].tolist()}
mine = np.array([[tuple(c) in cols for c in row] for row in H.tolist()])
d = (np.abs(H - B).sum(2) > 0) & mine
lab, n = ndimage.label(d, np.ones((3, 3)))
d = lab == 1 + int(np.argmax(ndimage.sum(d, lab, range(1, n + 1))))
d = ndimage.binary_fill_holes(d)                                  # (what her outline encloses is hers, though it matched)
fx, fy = round(px - cam[0]), round(floor - cam[1])
BOX = (fx - 64, fy - 112, fx + 64, fy + 16)
mask = Image.fromarray((d * 255).astype(np.uint8)).crop(BOX)
place = bare.crop(BOX)
place.save(HERE / "set.png")
g = green(place)
g.save(HERE / "set-green.png")
h = her.crop(BOX)
start = place.copy(); start.paste(h, (0, 0), mask); start.save(HERE / "start.png")
gs = g.copy(); gs.paste(h, (0, 0), mask); gs.save(HERE / "start-green.png")
ys, xs = np.nonzero(np.asarray(mask))
json.dump({"box": BOX, "her_x": px - cam[0] - BOX[0], "floor_row": 112, "rows": [int(ys.min()), int(ys.max())],
           "cols": [int(xs.min()), int(xs.max())]}, open(HERE / "place.json", "w"))
print("her rows", ys.min(), ys.max(), "cols", xs.min(), xs.max(), "her x in box", px - cam[0] - BOX[0], "errors", b.errors)
