"""Finding 4, VJ: the rough of three moments, the game's full view, from the game's own pictures (no generation): the block,
the second delivery, the thanks. r16-rough.png (2x). His own trolley with the suitcases where its laundry sack stood."""
import json, sys
from pathlib import Path
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from build_people import people_sheet  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
X = lambda m: round((m + 10) * 48)
FY = 848

ship = json.loads((ROOT / "assets/ship/ship.json").read_text("utf8"))["frames"]
shipart = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
things_d = json.loads((ROOT / "assets/sprites/things.json").read_text("utf8"))["frames"]
things_i = Image.open(ROOT / "assets/sprites/things.png").convert("RGBA")
def cut(sheet, d, k):
    f = d[k]["frame"]; return sheet.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
cases = cut(shipart, ship, "suitcases")
P = people_sheet(); pd = json.loads((ROOT / "assets/sprites/people.json").read_text("utf8")); A = pd["people"]["steward"]["anims"]
def person(i, c=80, n=pd["cols"]): return P.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c)).convert("RGBA")
H = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA"); hd = json.loads((ROOT / "assets/sprites/her.json").read_text("utf8"))
def her(name, k, flip):
    i = hd["anims"][name][k]; n = hd["cols"]; c = 84
    im = H.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c)); return ImageOps.mirror(im) if flip else im
trolley = ImageOps.mirror(Image.open(ROOT / "assets/source/things/steward-trolley.png").convert("RGBA"))

def unsacked(im, rail, x0, x1):
    """The laundry sack off it: everything over the top rail between its posts."""
    im = im.copy()
    for y in range(rail):
        for x in range(x0, x1):
            im.putpixel((x, y), (0, 0, 0, 0))
    return im

def rail_of(im, x):
    """The top rail's row: the first row of its grey-blue right across the trolley's top."""
    for y in range(15, 40):
        if all(im.getpixel((x + k, y))[:3] == (155, 171, 178) for k in range(0, 14)): return y
    raise SystemExit("no rail")

b = pt.Browser(stepped=True, closeups=False)
try:
    b.open("?play&at=steward&did=stage_clear", start=None); b.wait(0.8)
    b.eval(f"""(() => {{ const s = {S}, w = s.world;
        window.__hide = () => {{ s.player.setAlpha(0);
            for (const t of w.things) if (['haz_luggage_9','cart_steward','haz_cart_9_172','seat_tan_9_luggage'].includes(t.id)) (t.items||[]).forEach(i => i?.setAlpha?.(0));
            const st = w.people.byId.get ? w.people.byId.get('npc_steward') : w.people.byId.npc_steward;
            for (const k of Object.keys(st)) {{ const v = st[k]; for (const i of Array.isArray(v) ? v : [v]) if (i && typeof i.setAlpha === 'function') i.setAlpha(0); }}
            const walk = o => {{ for (const c of o.list || []) {{ if (c.texture && /tanger|fruit/i.test(c.texture.key)) c.setAlpha(0); walk(c); }} }}; walk(s.children); }};
        }})()""")
    def view(left, at, ajar=None):
        """The game's view with her (unseen) standing at `at`, so the decks round hers are dimmed as in play."""
        b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; s.player.body.reset({at}, {FY}); c.stopFollow(); }})()")
        for _ in range(8):
            b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; c.stopFollow(); c.centerOn({left + 240}, {FY - 65}); window.__hide();"
               f"for (const d of s.cabinDoorsDrawn) if (Math.abs(d.y-848)<3) d.img.setFrame(Math.abs(d.x - ({ajar or 1})) < 6 ? d.frame.replace(/-bg$/,'-ajar-bg') : d.frame); }})()")
            b.wait(0.25)
        b.eval("window.__hide()")
        im = walk.snap(b); sx, sy = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        return im, round(sx), round(sy)
    raw = {"a": view(X(179.75) - 260, X(178.2)), "b": view(X(180.5) + 29 - 220, X(178.2), X(179.6)), "c": view(X(172.5) + 40 - 220, X(174))}
finally:
    b.close()
import pickle
pickle.dump({k: (v[0].tobytes(), v[0].size, v[1], v[2]) for k, v in raw.items()}, open(Path(__import__('tempfile').gettempdir()) / "r16.pkl", "wb"))
s = Image.new("RGB", (480, 270 * 3 + 8))
for i, k in enumerate("abc"): s.paste(raw[k][0], (0, i * 274))
s.save(Path(__import__('tempfile').gettempdir()) / "r16-raw.png")

# --- Composed at the game's offsets ---
src = Image.open(OUT / "r16-bubble-src.png").convert("RGBA")
bub = src.crop((426, 372, 480, 415))      # (his thought, over the plain wall: cut out from its edges inward)
wall = lambda p: p[0] > 215 and 190 < p[1] < 232 and p[2] < 212 and p[0] - p[2] > 18
seen, todo = set(), [(x, y) for x in range(bub.width) for y in (0, bub.height - 1)] + [(x, y) for y in range(bub.height) for x in (0, bub.width - 1)]
while todo:
    q = todo.pop()
    if q in seen or not (0 <= q[0] < bub.width and 0 <= q[1] < bub.height) or not wall(bub.getpixel(q)): continue
    seen.add(q); bub.putpixel(q, (0, 0, 0, 0)); todo += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
bub = bub.crop(bub.getbbox())
lots = [cases, ImageOps.mirror(cases), cases.crop((0, 8, 28, 25))]

def trolley_in(im):
    """His clip's picture with the sack off: the picture, the trolley's middle, its top rail's row."""
    xs = [x for x in range(im.width) if im.getpixel((x, im.height - 4))[3]]
    for y in range(15, 45):
        run = best = 0; end = 0
        for x in range(im.width):
            run = run + 1 if im.getpixel((x, y))[:3] == (155, 171, 178) and im.getpixel((x, y))[3] else 0
            if run > best: best, end = run, x
        if best >= 26: break
    x0, x1 = end - best + 1, end
    im = unsacked(im, y, x0, x1 - 4)
    for yy in range(y):      # (and the sack's pale edge beside the far post)
        for xx in range(x1 - 4, im.width):
            q = im.getpixel((xx, yy))
            if q[3] and min(q[:3]) > 140: im.putpixel((xx, yy), (0, 0, 0, 0))
    return im, (x0 + x1) // 2, y

def stack(dst, mid, base, n, dx=(0, 2, -1)):
    for k in range(n):
        c = lots[k]; base -= c.height
        dst.alpha_composite(c, (mid - c.width // 2 + dx[k], base + 0))

def scene(k): return raw[k][0].convert("RGBA"), raw[k][1], FY - raw[k][2]
out = []
# 1. The block: he pulls, it does not come.
im, sx, fy = scene("a")
t, mid, rail = trolley_in(person(A["anims"]["tug"][5] if "anims" in A else A["tug"][5]))
px = X(182) - sx - mid; py = fy - 80
stack(im, px + mid, py + rail, 3); im.alpha_composite(t, (px, py))
im.alpha_composite(bub, (px + 12 - bub.width // 2 + 8, py + 18 - bub.height - 3))
im.alpha_composite(her("stand", 0, False), (X(179.75) - sx - 42, fy - 83)); out.append(im)
# 2. A delivery: she behind it, he out of the door's way, the hand at the cases.
im, sx, fy = scene("b")
tr = unsacked(trolley, 26, 6, 38); r = next(y for y in range(20, 40) if sum(tr.getpixel((x, y))[:3] == (155, 171, 178) for x in range(44)) >= 26)
tx = X(180.5) - sx
big = cases.crop((0, 15, 28, 25)); d = X(179.6) - sx
gap = d - 13; cx = gap + 3
piece = big.crop((6, 0, 28, 10)); im.alpha_composite(piece, (cx, fy - 79 + r - 10))
im.alpha_composite(cut(things_i, things_d, "door-hand-grip"), (gap, fy - 79 + r - 7))
stack(im, tx, fy - 79 + r, 2)
im.alpha_composite(tr, (tx - 25, fy - 79))
im.alpha_composite(her("push", 2, True), (tx + 29 - 42, fy - 83))
im.alpha_composite(person(A["toss"][5]), (d - 38 - 40, fy - 80)); out.append(im)
# 3. The thanks: the cases all gone, his card on its way to her.
im, sx, fy = scene("c")
tx = X(172.5) - sx
im.alpha_composite(tr, (tx - 25, fy - 79))
im.alpha_composite(person(A["toss"][6]), (tx - 46 - 40, fy - 80))
card = cut(things_i, things_d, "key-card-hk"); im.alpha_composite(card, (tx + 8, fy - 88))
im.alpha_composite(her("stand", 0, True), (tx + 46 - 42, fy - 83)); out.append(im)
s = Image.new("RGB", (960, 540 * 3 + 24), (20, 20, 28))
for i, o in enumerate(out): s.paste(o.convert("RGB").resize((960, 540), Image.NEAREST), (0, i * 552))
s.save(OUT / "r16-rough.png"); print("ok", mid, rail, r)
