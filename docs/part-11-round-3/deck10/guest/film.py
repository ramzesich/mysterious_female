"""10BD moving: his round outside and his knocking seen from inside, frame by frame in the running game (the game's rail, glass and slab
over him), a frame each 0.1 s of it. From the repo's root: python docs/part-11-round-3/deck10/guest/film.py"""
import base64, io, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import Browser, floor_y, room, wait
from walk import snap
OUT = Path(__file__).resolve().parent
P = ROOT / "assets/source/people"; RAW = P / "balcony_guest-raw"; B = ROOT / "assets/source/balconies/tries"
S = "window.__ship"; W = S + ".world"; D10 = floor_y(10)
X0 = 11776                                                 # the new clips' canvas in the world
def b64(im):
    f = io.BytesIO(); im.save(f, "PNG"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
def man(folder, middle):
    """An old clip of his: each frame on 112 x 80, its feet on row 78, `middle` its canvas's column that is his place."""
    out = []
    for f in sorted((P / "balcony_guest" / folder).glob("*.png")):
        im = Image.open(f).convert("RGBA"); c = Image.new("RGBA", (112, 80)); bb = im.getbbox()
        c.alpha_composite(im.crop((0, bb[1], im.width, bb[3])), (56 - middle, 78 - bb[3] + bb[1])); out.append(c)
    return out
clips = {c: [Image.open(f).convert("RGBA") for f in sorted((RAW / "clips" / c).glob("*.png"))] for c in ("grip", "tug", "turn", "rap", "inside")}
clips["wave"], clips["walk"] = man("wave", 43), man("walk", 34)
# His round: (clip, frame, where (None: the canvas's own place), his way).
ROUND = [("wave", i, 11847, -1) for i in (0, *range(9), 0, 0)]                     # he turns to her and waves
ROUND += [("grip", i, None, 1) for i in (0, *range(7))]                                 # takes hold of the handle
ROUND += [("tug", i, None, 1) for i in (*range(8), *range(8))]                          # two heaves
ROUND += [("turn", i, None, 1) for i in range(7)]                                       # to the glass
ROUND += [("rap", i, None, 1) for i in (*range(8), 0, 0, 0, *range(8), 0, 0)]           # knocks, listens, knocks
ROUND += [("turn", i, None, 1) for i in range(6, -1, -1)]                               # back to the handle
ROUND += [("tug", i, None, 1) for i in range(8)]                                        # one more heave
ROUND += [("grip", i, None, 1) for i in (6, 5, 4, 3, 0)]                                # and lets go
FPS = 10
b = Browser(stepped=True); out, inn = [], []
try:
    b.open("?reset&play&at=goggles10&cards=hk&did=bb1", start=None); wait(0.5)
    gr = room(b, "guest10"); gx = gr["doors"][1]["outX"]
    tex = {f"{c}-{i}": im for c, ims in clips.items() for i, im in enumerate(ims)}
    tex["door"] = Image.open(B / "unit-shut-2-clean.png").convert("RGBA").crop((6, 0, 125, 108))
    lock = Image.open(ROOT / "assets/source/popups/tries/icons/1.png").convert("RGBA"); tex["lock"] = lock.crop(lock.getbbox())
    for k, im in tex.items():
        b.eval(f"new Promise(r => {{ {S}.textures.once('addtexture-f-{k}', r); {S}.textures.addBase64('f-{k}', '{b64(im)}'); }})")
    b.teleport(gx - 76, D10, "promenade"); wait(0.8)
    b.eval(f"(g => {{ window.__g = g; g.sprite.setAlpha(0); }})({W}.people.byId.npc_balcony_guest); {W}.story.guestWaveAt = 1e12; {W}.story.guestHeyAt = 1e12")
    wait(0.1); cloudy = snap(b)
    b.eval(f"(g => {{ g.x -= 4000; {W}.people.place(g); }})(window.__g)"); wait(0.1); plain = snap(b)
    vx, vy = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    b.eval(f"window.__d = {S}.add.image(11756, 588, 'f-door').setOrigin(0, 0).setDepth({S}.DEPTH.exterior + 0.055); {S}.worldLayer.add(window.__d);"
           f"window.__m = {S}.add.image(0, {D10} + 2, 'f-tug-0').setOrigin(0.5, 1).setDepth(window.__g.sprite.depth); {S}.worldLayer.add(window.__m)")
    for c, i, x, way in ROUND:
        b.eval(f"window.__m.setTexture('f-{c}-{i}').setPosition({X0 + 56 if x is None else x}, {D10} + 2).setFlipX({str(way < 0).lower()})")
        wait(1 / FPS - 1 / 60); out.append((snap(b), X0 + 56 if x is None else x, c, i, way))
    b.eval("window.__m.destroy(); window.__d.destroy()")
    b.teleport(gr["doors"][0]["outX"], D10); wait(0.3); b.tap("e"); wait(1.0)
    b.teleport(gr["doors"][1]["x"] - 60, D10, "guest10"); wait(0.4)
    ivx, ivy = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    for _ in range(24): wait(1 / FPS - 1 / 60); inn.append(snap(b))
finally:
    b.close()
import numpy as np
floor = round(704 - vy)
diff = np.abs(np.array(cloudy.convert("RGB")).astype(int) - np.array(plain.convert("RGB")).astype(int)).sum(2) > 0
hx = round(11818 - vx); diff[:, :hx - 40] = False; diff[:, hx + 60:] = False; diff[floor - 50:] = False
ys, xs = np.nonzero(diff); box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
c = np.zeros(diff.shape + (4,), "uint8"); c[..., :3] = np.array(cloudy.convert("RGB")); c[..., 3] = diff * 255
cloud = Image.fromarray(c).crop(box); cx = cloud.width // 2
ImageDraw.Draw(cloud).rectangle((cx - 8, 5, cx + 7, 21), fill="#ffffff"); cloud.alpha_composite(tex["lock"], (cx - 5, 7))
def head(c, i, way):
    im = clips[c][i]; bb = im.crop((0, 0, 112, 34)).getbbox(); top = bb[1]
    row = im.crop((0, top, 112, top + 12)).getbbox(); mid = (row[0] + row[2]) / 2
    return round(mid - 56) * way
frames = []
for im, x, c, i, way in out:
    im = im.convert("RGBA"); im.alpha_composite(cloud, (round(x - vx) + head(c, i, way) - cx, floor - 66 - cloud.height))
    frames.append(im.convert("RGB").crop((100, 40, 420, 186)))
# From inside: the new door in the room's picture, he through its window.
redraw = Image.open(ROOT / "assets/source/ship/redeco/guest10-door/out-1.png").convert("RGB")
rx, ry = gr["x0"] - ivx, gr["floor"] - ivy - 128            # the room's picture's corner on the screen
ins = []
for k, im in enumerate(inn):
    im = im.convert("RGB"); sky = im.copy()
    im.paste(redraw.crop((83, 25, 122, 112)), (round(rx + 243), round(ry + 41)))
    win = (round(rx + 251), round(ry + 47), round(rx + 274), round(ry + 89))
    pane = sky.crop(win)                                   # (what is outside, the old door's bar out of it)
    bar = round(rx + 261) - win[0]; pane.paste(pane.crop((bar + 3, 0, bar + 6, pane.height)), (bar, 0))
    him = clips["inside"][k % 8 if k % 12 < 8 else 0]
    layer = pane.convert("RGBA"); layer.alpha_composite(him.crop((24, 0, 80, 80)), (0, round(704 - ivy) - 78 - win[1])) if round(704 - ivy) - 78 - win[1] >= 0 else layer.alpha_composite(him.crop((24, 78 + win[1] - round(704 - ivy), 80, 80)), (0, 0))
    im.paste(layer.convert("RGB"), win[:2]); ins.append(im.crop((100, 40, 420, 186)))
def gif(fs, name, z=3):
    fs = [f.resize((f.width * z, f.height * z), 0) for f in fs]
    fs[0].save(OUT / name, save_all=True, append_images=fs[1:], duration=1000 // FPS, loop=0, disposal=1)
gif(frames, "film-outside.gif"); gif(ins, "film-inside.gif")
pick = [5, 18, 21, 25, 38, 40, 45, 62]
sheet = Image.new("RGB", (320 * 3 + 12, 146 * 3 + 12), (20, 20, 28))
for j, f in enumerate([frames[p] for p in pick] + [ins[1]]): sheet.paste(f, (j % 3 * 326, j // 3 * 152))
sheet.resize((sheet.width * 2, sheet.height * 2), 0).save(OUT / "film.png")
print(len(frames), "frames", len(frames) / FPS, "s")
