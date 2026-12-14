"""10BH, the fan sitting on the aft stairs behind the "BIG GAME" rope: his round filmed in the running game, at the flight's own depth
(the glass railing and the rope over him). From the repo's root: python docs/part-11-round-3/deck10/fan/film.py"""
import base64, io, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import Browser, exact_x, floor_y, wait
from walk import snap
from palettize import palettize
OUT = Path(__file__).resolve().parent; RAW = ROOT / "assets/source/people/fan_c-raw/clips"
S = "window.__ship"; FOOT, STEP = 9856, 176 / 18
TREAD = 3                                                  # the step his feet are on
WASH, WALL = 0.12, (0xB3, 0x5F, 0x4A)
def b64(im):
    f = io.BytesIO(); im.save(f, "PNG"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
def ready(im):
    im = palettize(im).transpose(Image.FLIP_LEFT_RIGHT); a = im.split()[3]
    out = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, WALL), WASH).convert("RGBA"); out.putalpha(a); return out
frames = {f"{c}-{i}": ready(Image.open(RAW / c / f"{i}.png").convert("RGBA")) for c in ("cheer", "drink") for i in range(12)}
# (Rest, a drink, rest, two cheers.)
ROUND = ["drink-0"] * 8 + [f"drink-{i}" for i in (1, 2, 3, 4, 5, 6, 7, 6, 7, 8, 9, 10, 11)] + ["drink-0"] * 8 + [f"cheer-{i}" for i in range(12)] * 2
b = Browser(stepped=True); out = []
try:
    b.open("?reset&play&at=sheet10&did=bb1", start=None); wait(0.5)
    for k, im in frames.items():
        b.eval(f"new Promise(r => {{ {S}.textures.once('addtexture-f-{k}', r); {S}.textures.addBase64('f-{k}', '{b64(im)}'); }})")
    b.teleport(exact_x(194.6), floor_y(10)); wait(0.8)
    b.eval(f"{S}.world.people.byId.blk_fan_c.items.forEach(i => i.setAlpha(0))")
    x, y = round(FOOT + STEP * TREAD) - 35, floor_y(10) - 8 * TREAD - 77
    b.eval(f"window.__m = {S}.add.image({x}, {y}, 'f-drink-0').setOrigin(0, 0).setDepth({S}.DEPTH.playerBehind + 0.02); {S}.worldLayer.add(window.__m)")
    for k in ROUND:
        b.eval(f"window.__m.setTexture('f-{k}')"); wait(0.1 - 1 / 60); out.append(snap(b).convert("RGB").crop((150, 50, 400, 186)))
finally:
    b.close()
big = [f.resize((750, 408), 0) for f in out]
big[0].save(OUT / "film.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
sheet = Image.new("RGB", (506, 136), (20, 20, 28)); sheet.paste(out[2], (0, 0)); sheet.paste(out[33], (256, 0))
sheet.resize((1518, 408), 0).save(OUT / "film.png"); print(len(ROUND) / 10, "s")
