"""10BD, the guest locked out on his balcony made to read: the rough for the user (2026-12-14). His stills stood in the running game
in place of his picture (so the game's own rail, glass and slab are over them); the cloud's new icon and the view from inside his
cabin laid on by PIL. From the repo's root: python docs/part-11-round-3/deck10/guest/rough.py"""
import base64, io, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import Browser, exact_x, floor_y, room, wait
from walk import snap
OUT = Path(__file__).resolve().parent
T = ROOT / "assets/source/people/balcony_guest-raw/tries"
S = "window.__ship"; W = S + ".world"
img = lambda n: Image.open(T / f"{n}.png").convert("RGBA")

def unmarked(im):
    """The generator's knocking marks out: every piece but the man."""
    from scipy import ndimage; import numpy as np
    a = np.array(im); lab, n = ndimage.label(a[..., 3] > 0, np.ones((3, 3)))
    big = np.argmax(ndimage.sum(a[..., 3] > 0, lab, range(1, n + 1))) + 1
    a[lab != big] = 0
    return Image.fromarray(a)

def fist(im):
    """(The last of the marks, the one that touches his fist.)"""
    im.paste((0, 0, 0, 0), (46, 0, 80, 22))
    return im

def b64(im):
    f = io.BytesIO(); im.save(f, "PNG"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()

DOORS = {n: Image.open(ROOT / f"assets/source/balconies/tries/unit-shut-{n}-clean.png").convert("RGBA").crop((6, 0, 125, 108)) for n in (1, 2)}

def icon():
    """The game's own padlock, alone (the user: "Just put a lock in his bubble, no need for a door icon, that looks overloaded")."""
    lock = Image.open(ROOT / "assets/source/popups/tries/icons/1.png").convert("RGBA")
    return lock.crop(lock.getbbox())

def barless(im):
    """(The bar he was drawn pulling at: the door's own handle is there.)"""
    im = im.copy()
    for x in range(42, 48):                                # (its outline with it, over his upper fist and under his lower one)
        for y in (*range(20, 33), *range(45, 52)):
            im.putpixel((x, y), (0, 0, 0, 0))
    return im

b = Browser(stepped=True)
try:
    b.open("?reset&play&at=goggles10&cards=hk&did=bb1", start=None); wait(0.5)
    gr = room(b, "guest10"); gx = gr["doors"][1]["outX"]; D10 = floor_y(10)
    shots = {}
    # (He faces aft, the handle ahead of him, and pulls forward, the way that door slides.)
    HX = {1: 11818, 2: 11822}                              # the two handles
    poses = {(f"{k}{n}"): v for n in (1, 2) for k, v in {"tug": (barless(img("tug-1")), HX[n] - 4.5), "knock": (fist(unmarked(img("knock-1"))), 11840)}.items()}
    for n, im in DOORS.items():
        b.eval(f"new Promise(r => {{ {S}.textures.once('addtexture-door-{n}', r); {S}.textures.addBase64('door-{n}', '{b64(im)}'); }})")
    for name, (im, x) in poses.items():
        b.eval(f"new Promise(r => {{ {S}.textures.once('addtexture-mock-{name}', r); {S}.textures.addBase64('mock-{name}', '{b64(im)}'); }})")
    b.teleport(gx - 72, D10, "promenade"); wait(0.8)
    # (His cloud as the game draws it, by what it changes in the picture.)
    b.eval(f"(g => {{ window.__g = g; g.sprite.setVisible(false); }})({W}.people.byId.npc_balcony_guest)")
    b.eval(f"{S}.guestWaveAt = 1e12; {W}.story.guestWaveAt = 1e12")
    b.eval(f"(g => {{ g.sprite.setAlpha(0); }})(window.__g)"); wait(0.1); shots["cloud"] = snap(b)
    b.eval(f"(g => {{ g.x -= 4000; {W}.people.place(g); }})(window.__g)"); wait(0.2); shots["empty"] = snap(b)
    shots["out"] = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    for name, (im, x) in poses.items():
        b.eval(f"window.__d?.destroy(); window.__d = {S}.add.image(11756, 588, 'door-{name[-1]}').setOrigin(0, 0).setDepth({S}.DEPTH.exterior + 0.055); {S}.worldLayer.add(window.__d)")
        b.eval(f"window.__m?.destroy(); window.__m = {S}.add.image({x}, {D10} + 2, 'mock-{name}').setOrigin(0.5, 1).setDepth(window.__g.sprite.depth); {S}.worldLayer.add(window.__m)")
        wait(0.05); shots[name] = snap(b)
    b.eval("window.__m.destroy()")
    b.teleport(gr["doors"][0]["outX"], D10); wait(0.3); b.tap("e"); wait(1.0)
    b.teleport(gr["doors"][1]["x"] - 60, D10, "guest10"); wait(0.4); shots["inside"] = snap(b)
    shots["v"] = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
finally:
    b.close()
import numpy as np
ox, oy = (round(v) for v in shots["out"])
E = np.array(shots["empty"].convert("RGB")).astype(int); C = np.array(shots["cloud"].convert("RGB")).astype(int)
hx, floor = 11818 - ox, 704 - oy
diff = np.abs(E - C).sum(2) > 0
diff[:, :hx - 40] = False; diff[:, hx + 60:] = False; diff[floor - 50:] = False
ys, xs = np.nonzero(diff); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); print("cloud", box)
cloud = np.zeros(C.shape[:2] + (4,), "uint8"); cloud[..., :3] = C; cloud[..., 3] = diff * 255
cloud = Image.fromarray(cloud).crop(box)
cx = (box[2] - box[0]) // 2
def outside(name, head):
    im = shots[name].convert("RGBA"); c = cloud.copy(); n = int(name[-1])
    ImageDraw.Draw(c).rectangle((cx - 8, 5, cx + 7, 21), fill="#ffffff"); k = icon(); c.alpha_composite(k, (cx - k.width // 2, 13 - k.height // 2))
    im.alpha_composite(c, (head - c.width // 2, floor - 66 - c.height))
    return im
for n, label in ((1, "10BF"), (2, "10BG")):
    A, B = outside(f"tug{n}", HX[n] - ox - 22), outside(f"knock{n}", 11840 - ox)
    sheet = Image.new("RGB", (330, 2 * 130 + 4), (20, 20, 28))
    for i, m in enumerate((A, B)): sheet.paste(m.convert("RGB").crop((130, 56, 460, 186)), (0, i * 134))
    sheet.resize((1320, 1056), 0).save(OUT / f"door-{label}.png"); pair = globals().setdefault("pair", []); pair.append(A.convert("RGB").crop((222, 56, 356, 160)))
two = Image.new("RGB", (134 * 2 + 6, 104), (20, 20, 28)); two.paste(pair[0], (0, 0)); two.paste(pair[1], (140, 0))
two.resize((two.width * 5, 520), 0).save(OUT / "doors.png")
