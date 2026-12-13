"""Finding 4, VJ with VN: the whole scene in motion, composed over the real corridor at the game's offsets, every picture a function
of one clock (the build's). r18-scene.gif (2x), r18-scene.png (its moments). `--bare` shoots the corridor again."""
import json, math, sys, tempfile
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
T_ = Path(tempfile.gettempdir()); BARE = HERE / "r18-corridor.png"
X = lambda m: round((m + 10) * 48)
M0, M1 = 164, 190
if "--bare" in sys.argv or not BARE.exists():
    import playtest as pt, walk
    src = (HERE / "r16_rough.py").read_text("utf8"); a = src.index('    b.eval(f"""(() => {{ const s'); z = src.index("    def view(")
    b = pt.Browser(stepped=True, closeups=False)
    try:
        b.open("?play&at=steward&did=stage_clear", start=None); b.wait(0.8)
        exec(src[a:z].replace("\n    ", "\n").lstrip(), {"b": b, "S": "window.__ship"})
        b.eval(f"window.__ship.player.body.reset({X(146)}, 848)"); b.wait(0.5)      # (out of reach of their wishes and of every door)
        walk_snap = walk.snap
        walk.snap = lambda bb: (bb.eval("window.__hide()"), walk_snap(bb))[1]
        walk.panorama(b, 9, M0, M1).save(BARE)
    finally: b.close()
bare = Image.open(BARE).convert("RGBA"); FY = 150; XO = X(M0)
def at(p): return Image.open(ROOT / p).convert("RGBA")
sd = json.loads((ROOT / "assets/ship/ship.json").read_text("utf8"))["frames"]; si = at("assets/ship/ship.png")
td = json.loads((ROOT / "assets/sprites/things.json").read_text("utf8"))["frames"]; ti = at("assets/sprites/things.png")
def cut(i, d, k): f = d[k]["frame"]; return i.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
ajar = cut(si, sd, "door-cabin-ajar-bg"); card = cut(ti, td, "key-card-hk")
MAN = "assets/source/people/steward/"
clip = lambda n, c: [at(f"{MAN}{n}/{k}.png") for k in range(c)]
def cell(im):      # (his 64 px frames in an 80 px cell, feet on its bottom row)
    b = im.getbbox(); c = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); c.alpha_composite(im, (8, 80 - b[3])); return c
tug, tugwalk, wheel = clip("tug", 8), clip("tugwalk", 8), clip("wheel", 10)
from build_people import people_sheet
P = people_sheet(); pd = json.loads((ROOT / "assets/sprites/people.json").read_text("utf8")); A = pd["people"]["steward"]["anims"]
def person(i, c=80, n=pd["cols"]): return P.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c)).convert("RGBA")
idle, thanks, toss, walkc = ([person(i) for i in A[k]] for k in ("idle", "thanks", "toss", "walk"))
H = at("assets/sprites/her.png"); hd = json.loads((ROOT / "assets/sprites/her.json").read_text("utf8"))
HEADS = [0, -1, -2, -2, 0, 0, -1, -1]       # (her push's frames: her fringe whole, assets/source/her/push2/mend_hair.py, not yet in her sheet)
def her(name, k):
    cell = lambda i: H.crop((i % hd["cols"] * 84, i // hd["cols"] * 84, i % hd["cols"] * 84 + 84, i // hd["cols"] * 84 + 84))
    fr = hd["anims"][name]; k %= len(fr); im = cell(fr[k])
    if name == "push": im.paste(cell(fr[0]).crop((48, 26, 56, 37)), (48, 26 + HEADS[k]))
    return ImageOps.mirror(im)
arm = at("assets/source/things/pillow-hand.png") if (ROOT / "assets/source/things/pillow-hand.png").exists() else Image.new("RGBA", (23, 10)); troll = at("assets/source/things/steward-trolley-bare.png"); lots = [at(f"assets/source/things/pillow-lot-{n}.png") for n in (1, 2, 3)]; flats = [None] + [at(f"assets/source/things/pillow-lot-{n}-flat.png") for n in (2, 3)]
# --- The clock's marks (ms) and places (px) ---
PUSH, STOP, START = 40, 20, X(182)
DOORS = [X(179.6), X(175.6), X(171.6)]
GIVES = [0, 0, 0, 1, 3, 4, 2, 0]      # (px the trolley gives as he tugs, by his clip's frame: assets/source/people/steward-raw/apart.py)
HER = 33      # (her middle from the trolley's as drawn: 31 is how she stood in the first preview, its trolley 2 px forward of this one; 2 px further, the user, 2026-12-13)
HOLD = 1050                                                      # (she takes hold)
RAIL = 53; LOTS = [(1, 0, 25), (1, 22, 27), (1, 46, 28)]        # (its middle, its foot over the rail, its height)
OPEN, REACH, GRIP, PULL, SHUT = 200, 260, 150, 420, 200
CALL = 1400; BACK = 220; IN = 1150; GO = 1400                    # (before the push; he steps back; he steps in again; on)
marks, t, x = [], CALL, START
for d in DOORS:
    t1 = t + (x - d - STOP) / PUSH * 1000; marks.append((t, t1, x, d)); x = d + STOP; t = t1 + GO
FREE = marks[-1][1] + 1250; THANK = FREE + 100; TOSS = THANK + 9 / 14.4 * 1000; CARD = TOSS + 5 / 8 * 1000; CAUGHT = CARD + 620
OFF = CAUGHT + 500; END = OFF + 3600
ease = lambda k: k * k
def drop(ms, h):      # (the pile above comes down onto the rail: a fall, one small bounce)
    g = 0.0011; f = math.sqrt(2 * h / g)
    if ms <= 0: return h
    if ms < f: return h - g * ms * ms / 2
    b = ms - f; return max(0, 2 * math.sin(math.pi * b / 130)) if b < 130 else 0
def state(T):
    cart, served, deliv, pushing = START, 0, None, False
    for i, (a, b, x0, d) in enumerate(marks):
        if T >= a: cart = x0 - min(T - a, b - a) * PUSH / 1000; pushing = a <= T < b
        if T >= b: deliv = (i, T - b, d); served = i
    return cart, served, deliv, pushing
def frame(T):
    im = bare.copy(); put = lambda p, xx, up, flip=False: im.alpha_composite(p, (int(round(xx)) - XO, FY - up)) if 0 <= int(round(xx)) - XO < im.width - p.width else None
    cart, served, dl, pushing = state(T); k = int(T / 1000 * (8 if pushing else 6)) % 8
    grip = T < marks[-1][1] and (dl is None or pushing or dl[1] >= IN)      # (his hands on the handle)
    held = T >= HOLD      # (once her hands are on it, it does not give: he holds still till she pushes)
    if grip and not pushing and held: k = 0
    off = -GIVES[k] if grip and not held else 0
    cart = math.floor(cart); cp = cart
    # The door ajar, the hand, the lot going in; what is over it comes down.
    pulled = None
    if dl and dl[1] < OPEN + REACH + GRIP + PULL + SHUT:
        i, ms, d = dl; im.alpha_composite(ajar, (d - 17 - XO, FY - ajar.height))
        q = ms - OPEN; c = d - 12; far = cp + 1 + 18 - c + 2; reach = cp + 1 - 17 + 3 - c
        tip = reach * math.sin(math.pi / 2 * min(1, max(0, q / REACH))); p = ease(min(1, max(0, (q - REACH - GRIP) / PULL)))
        pulled = (i, p, far, c, tip, q)
    if T < FREE + 1e9:
        for n in range(3):
            if dl and n < dl[0] or (dl and n == dl[0]): continue
            mx, foot, h = LOTS[n]; base = LOTS[served][1] if dl else 0
            if dl:
                i, ms, d = dl; was = foot - LOTS[i][1]; now_ = foot - (LOTS[i + 1][1] if i < 2 else 0)
                lift = now_ + drop(ms - (OPEN + REACH + GRIP + PULL * 0.45), was - now_)
            else: lift = foot
            sway = round(math.sin(T / 190) * 0.7 * (n - (dl[0] + 1 if dl else 0))) if (pushing or not dl) else 0
            pic = flats[n] if dl and n == dl[0] + 1 and lift < 2.5 else lots[n]
            put(pic, cp + off + mx - pic.width / 2 + sway, RAIL + round(lift) + pic.height)
    if pulled and pulled[1] < 1:
        i, p, far, c, tip, q = pulled; lot = flats[i] or lots[i]
        dx = -p * far; up = RAIL - round(min(1, p * 1.6) * 8)
        left = cp + 1 - lot.width / 2 + dx; cx = int(max(0, c - left)); L = lot.crop((cx, 0, lot.width, lot.height))
    base = math.floor(cart)
    if T < OFF: put(troll, base - 21 + off, troll.height)
    if grip: put((tugwalk if pushing else tug)[k], base - 56 + off, 80)
    if pulled and pulled[1] < 1:
        if L.width: put(L, left + cx, up + lot.height)
        hx = c - arm.width * (1 - min(1, max(0, math.sin(math.pi / 2 * min(1, max(0, q / REACH)))))) + dx; hc = int(max(0, round(c - hx)))
        if q > 0 and hc < arm.width: put(arm.crop((hc, 0, arm.width, arm.height)), round(hx) + hc, up + 11)
    elif dl and dl[1] < OPEN + REACH + GRIP + PULL: pass
    # Him, off the handle: back out of the door's way, in again; his thanks, the card; the trolley wheeled away aft.
    if not grip and T < OFF:
        ms = dl[1]; at_, away = cart - 39, dl[2] - 36
        if dl[0] < 2 and ms > IN - BACK: px = away + (at_ - away) * (ms - IN + BACK) / BACK; pic = walkc[int(ms / 90) % 6]
        elif ms < BACK: px = at_ + (away - at_) * ms / BACK; pic = walkc[5 - int(ms / 90) % 6]
        elif THANK <= T < TOSS: px = away; pic = thanks[min(8, int((T - THANK) / 1000 * 14.4))]
        elif TOSS <= T < TOSS + 1000: px = away; pic = toss[min(7, int((T - TOSS) / 125))]
        elif T > OFF - 250: px = away + (at_ - away) * (T - OFF + 250) / 250; pic = walkc[int(T / 90) % 6]
        else: px = away; pic = idle[int(T / 250) % 4]
        put(pic, px - 40, 80)
    hx = cart + HER + (12 if not held else 0)
    if T >= OFF:
        w = math.floor(cart + (T - OFF) * 0.046); put(troll, w - 21, troll.height); put(wheel[int((T - OFF) / 1000 * 14) % 10], w - 56, 80)
        hx -= max(0, T - OFF - 250) * 0.150
    if pushing: hp = her("push", int(T / 1000 * 11))
    elif T >= OFF + 250: hp = her("run", int(T / 80))
    elif not held: hp = her("stand", 0)
    elif T < FREE: hp = her("push", 0)
    else: hp = her("stand", 0)
    put(hp, hx - 42, 83)
    if CARD <= T < CAUGHT:
        q = (T - CARD) / (CAUGHT - CARD); x0 = DOORS[2] - 36 + 19; put(card, x0 + (hx - x0) * q - 4, round(37 + 3 * q + 62 * 4 * q * (1 - q) * 0.55) + 10)
    c = int(min(max(hx - XO - 220, 0), im.width - 480)); return im.crop((c, 0, c + 480, 172)).convert("RGB")
if __name__ == "__main__":
    fs = [frame(T) for T in range(0, int(END), 70)]
    big = [f.resize((960, 344), Image.NEAREST) for f in fs]
    # (One palette for the whole of it, no dither: a palette a frame had the colours shift.)
    pal = Image.new("RGB", (960, 344 * 6))
    for i in range(6): pal.paste(big[i * len(big) // 6 + 12], (0, i * 344))
    pal = pal.quantize(255, dither=Image.Dither.NONE); big = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in big]
    big[0].save(HERE / "r18-scene.gif", save_all=True, append_images=big[1:], duration=70, loop=0, optimize=False, disposal=1)
    m = marks; pick = [700, m[0][1] - 500, m[0][1] + OPEN + REACH, m[0][1] + 790, m[0][1] + 960, m[1][0] + 2400, m[1][1] + 760, m[2][1] + 760, TOSS + 500, CARD + 300, OFF + 900, OFF + 2200]
    one = [f.crop((110, 10, 270, 162)) for f in (frame(m[0][1] + q) for q in range(0, 1400, 100))]
    z = Image.new("RGB", (7 * 162, 2 * 154), (20, 20, 28))
    for i, f in enumerate(one): z.paste(f, (i % 7 * 162, i // 7 * 154))
    z.resize((z.width * 2, z.height * 2), Image.NEAREST).save(HERE / "r18-delivery.png")
    s = Image.new("RGB", (976, 6 * 180), (20, 20, 28))
    for i, T in enumerate(pick): s.paste(frame(T), (i % 2 * 490, i // 2 * 180 + 4))
    s.resize((1952, 2160), Image.NEAREST).save(HERE / "r18-scene.png"); print(len(fs), "frames", round(END), "ms", [round(v) for a in m for v in a[:2]])
