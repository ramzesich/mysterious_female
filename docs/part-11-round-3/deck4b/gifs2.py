"""Deck 4's fill, the preview's GIFs, made again (the user, 2026-11-30: the first ones did not make sense): each on the
game's own screen of its spot (screens.py; floor line on row 200), 10 frames a second, at 2x; every frame also laid out
on a sheet (`<name>-sheet.png`) to be read whole before it is shown.

- Walkers move along their beats at the pace of their planted foot (measured: the tourist 4.7 px a frame, the
  stewardess 5.8, the towel steward 4.2; their clips at 8 frames a second), stop at their door with their back to us
  (their own north view), turn at their beat's ends.
- 42: she runs in from aft, meets him walking, bounces and sits (gag 10f, `cart-bounce` as the game places it: 18 px
  behind her, from its 4th frame 2 px lower); he holds his map out (`show`); the close-up over a dim at 2x; it closes;
  a fade; she stands where she sat, he walks back to his door.
- 44: the two kids on their doorways' thresholds, the pillow at the holder's toes 0.9 s, the throw at 10 frames a
  second, from the frame it leaves the hands the pillow is the game's, a lob turning a quarter at a time to the other's
  toes (the siege's flight, its peak 80 px over the floor), and back; then she runs in under it: bonked (gag 26,
  `pillow-sit`, 3 px under her foot), the thrower cheers.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "assets/source/people/tries-deck4"
SCR = Path(__file__).parent / "screens"
OUT = Path(__file__).parent / "gifs"
FLOOR = 200
Z = 2
LEFT = {"42": 22.0, "49": 82.0, "44": 148.0, "45": 171.2}

her_sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
her_meta = json.load(open(ROOT / "assets/sprites/her.json"))
gag_sheet = Image.open(ROOT / "assets/sprites/her-mishaps.png").convert("RGBA")
gag_meta = json.load(open(ROOT / "assets/sprites/her-mishaps.json"))


def cell(sheet, meta, i):
    c, cols = meta["cell"], meta["cols"]
    return sheet.crop(((i % cols) * c, (i // cols) * c, (i % cols + 1) * c, (i // cols + 1) * c))


class Clip:
    """A clip's frames, placed by the clip's own anchor: its first frame's figure middle (x), the clip's lowest row (y)."""

    def __init__(self, ims, k=1.0):
        if k != 1:
            ims = [im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST) for im in ims]
        self.ims = ims
        b = ims[0].getbbox()
        self.cx = (b[0] + b[2]) / 2
        self.low = max(im.getbbox()[3] for im in ims)
        self.dy = 0

    def put(self, f, i, x, flip=False, dy=None):
        dy = self.dy if dy is None else dy
        im = self.ims[i % len(self.ims)]
        cx = self.cx
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
            cx = im.width - self.cx
        f.alpha_composite(im, (round(x - cx), FLOOR - self.low + dy))


def folder(p, k=1.0, dy=0):
    fs = sorted(p.glob("*.png"), key=lambda q: int(q.stem))
    c = Clip([Image.open(f).convert("RGBA") for f in fs], k)
    c.dy = dy
    return c


def still(p, k=1.0, dy=0):
    c = Clip([Image.open(p).convert("RGBA")], k)
    c.dy = dy
    return c


# The three walkers stand 1 px lower than their sheet stands them (the user, 2026-11-30: "Shift the three walkers here
# one pixel down"; in the game `dy` -1, as deck 5's three at the desk).
LOW = 1

# A door that opens a little while one of them stands at it with their back to us (the user, 2026-11-30: "the door has
# to slightly open and close, for it to make sense"): the game's own ajar door, the stewardess's with its stickers.
ship = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
frames_meta = json.load(open(ROOT / "assets/ship/ship.json"))["frames"]


def atlas(n):
    f = frames_meta[n]["frame"]
    return ship.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


AJAR = {"door-cabin-ajar-bg": atlas("door-cabin-ajar-bg"),
        "stickers": Image.open(ROOT / "assets/source/things/tries/deck4/door-ajar/door-cabin-stickers-1-ajar-bg.png").convert("RGBA")}


def save(name, frames):
    seq = [f.resize((f.width * Z, f.height * Z), Image.NEAREST).convert("RGB").convert("P", palette=Image.ADAPTIVE) for f in frames]
    seq[0].save(OUT / f"{name}.gif", save_all=True, append_images=seq[1:], duration=100, loop=0)
    w, h = frames[0].size
    per = 8
    rows = (len(frames) + per - 1) // per
    sheet = Image.new("RGB", (per * w, rows * (h + 12)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(frames):
        x, y = (i % per) * w, (i // per) * (h + 12)
        sheet.paste(f.convert("RGB"), (x, y + 12))
        d.text((x + 2, y), str(i), fill=(0, 0, 0))
    sheet.save(OUT / f"{name}-sheet.png")
    print(OUT / f"{name}.gif", len(frames))


def px(spot, m):
    return (m - LEFT[spot]) * 48


# Her, as the game draws her: her sheet's 84 px cell by its middle, its bottom row 1 px under the floor line.
HER_RUN = [cell(her_sheet, her_meta, i) for i in her_meta["anims"]["run"]]
HER_STAND = cell(her_sheet, her_meta, her_meta["anims"]["stand"][0])
HER_JUMP = {k: cell(her_sheet, her_meta, her_meta["anims"][k][0]) for k in ("rise", "apex", "fall")}


def her(f, im, x, flip, up=0):
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(im, (round(x - 42), round(FLOOR + 1 - 84 - up)))


def gag(f, name, i, x, flip, sink=0):
    """A gag's frame as `fallGag` places it: the 112 px cell by its middle at x, its bottom on her foot + sink."""
    im = cell(gag_sheet, gag_meta, gag_meta["anims"][name][i])
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    f.alpha_composite(im, (round(x - 56), FLOOR + sink - 112))


def dimmed(f, a):
    g = f.copy()
    g.alpha_composite(Image.new("RGBA", f.size, (0, 0, 0, a)))
    return g


def walker(spot, name, clip, slide, beat, stops, rounds, pause=0, ajar="door-cabin-ajar-bg"):
    """A walker over its beat [m0, m1], aft first; at each stop (m) on the way aft, its back to us 1.5 s; then back."""
    bg = Image.open(SCR / f"{spot}.png").convert("RGBA")
    walk = folder(T / name / clip, dy=LOW)
    back = still(T / name / "north.png", dy=LOW)
    v = slide * 8 / 10
    frames, t = [], 0
    for _ in range(rounds):
        x, x1 = px(spot, beat[0]), px(spot, beat[1])
        todo = sorted(px(spot, s) for s in stops)
        while x < x1:
            if todo and x + v >= todo[0]:
                x = todo.pop(0)
                for k in range(16):           # shut 0.3 s, a little open 1 s, shut again
                    f = bg.copy()
                    if 3 <= k < 13:
                        # (stood as the corridor's door: its left 17 px from its middle's px, the sticker door's 36 px too)
                        f.alpha_composite(AJAR[ajar], (round(x) - 17, FLOOR - 74))
                    back.put(f, 0, x)
                    frames.append(f)
                if x >= x1:
                    break
                continue
            x = min(x1, x + v)
            t += 1
            f = bg.copy()
            walk.put(f, int(t * 0.8), x)
            frames.append(f)
        x0 = px(spot, beat[0])
        while x > x0:
            x = max(x0, x - v)
            t += 1
            f = bg.copy()
            walk.put(f, int(t * 0.8), x, flip=True)
            frames.append(f)
        for _ in range(pause):            # at the beat's forward end, a moment facing what is there
            f = bg.copy()
            walk.put(f, 0, x, flip=True)
            frames.append(f)
    return frames


def tourist():
    bg = Image.open(SCR / "42.png").convert("RGBA")
    walk, show, back = folder(T / "tourist/walk-map", dy=LOW), folder(T / "tourist/show", dy=LOW), still(T / "tourist/north.png", dy=LOW)
    mp = Image.open(ROOT / "assets/source/closeups/tries/map/map.png").convert("RGBA")
    mp = mp.resize((mp.width * 2, mp.height * 2), Image.NEAREST)
    v = 4.7 * 0.8
    frames = []
    door = px("42", 24.9)
    for _ in range(12):                   # at his door, his back to us
        f = bg.copy()
        back.put(f, 0, door)
        frames.append(f)
    # She runs in from aft and hops the luggage at 30 m (its hop comes down at 28.9 m): off at 31.15 m, 350 px/s up,
    # 900 px/s/s down, 140 px/s along (PLAYER), down 0.78 s later.
    x, hx, t = door, 480 + 30, 0
    off, air = px("42", 31.15), None
    while True:                           # he walks aft from his door
        t += 1
        x += v
        hx -= 14
        landed = air is None or air >= 0.78
        # (They meet when her hands meet his map, 26 px between their middles: at the walkers' reach of 15 px her picture
        # ran into his for two frames before the bounce.)
        if landed and hx - x < 26:
            hx = x + 26
        f = bg.copy()
        walk.put(f, int(t * 0.8), x)
        if air is None and hx <= off:
            air = 0
        if air is not None and air < 0.78:
            air += 0.1
            up, vy = 350 * air - 450 * air * air, 350 - 900 * air
            her(f, HER_JUMP["rise" if vy > 120 else "apex" if vy > -120 else "fall"], hx, True, max(0, up))
        else:
            her(f, HER_RUN[int(t * 1.4) % 8], hx, True)
        frames.append(f)
        if landed and hx - x <= 26:
            break
    print("42: they meet with him at", round(LEFT["42"] + x / 48, 2), "m, she at", round(LEFT["42"] + hx / 48, 2))
    wf = int(t * 0.8)
    gx = hx + 18                          # fallGag: 18 px behind her
    for i in range(6):                    # her bounce at 10 a second, from its 4th frame 2 px lower
        f = bg.copy()
        walk.put(f, wf, x)
        gag(f, "cart-bounce", i, gx, True, sink=2 if i >= 3 else 0)
        frames.append(f)
    sat = lambda f: gag(f, "cart-bounce", 5, gx, True, sink=2)
    for _ in range(4):
        f = bg.copy()
        walk.put(f, wf, x)
        sat(f)
        frames.append(f)
    for i in range(12):                   # he lowers his map and holds it out to her (8 a second)
        f = bg.copy()
        show.put(f, min(8, int(i * 0.8)), x)
        sat(f)
        frames.append(f)
    last = frames[-1]
    for _ in range(25):                   # its close-up
        f = dimmed(last, 90)
        f.alpha_composite(mp, ((480 - mp.width) // 2, (270 - mp.height) // 2))
        frames.append(f)
    for a in (90, 170, 255):              # closed; a fade
        frames.append(dimmed(last, a))
    # she stands where she sat: her body under her head as she sat (the bounce's last frame, its head 2 px aft of the
    # gag's middle when turned forward)
    hx = gx + 2
    stood = bg.copy()
    walk.put(stood, 0, x, flip=True)
    her(stood, HER_STAND, hx, True)
    for a in (170, 80):                   # she stands where she sat
        frames.append(dimmed(stood, a))
    for _ in range(6):
        frames.append(stood.copy())
    for i in range(20):                   # he walks back to his door
        x -= v
        f = bg.copy()
        walk.put(f, int(i * 0.8), x, flip=True)
        her(f, HER_STAND, hx, True)
        frames.append(f)
    return frames


def kid_clip(name, k=0.72):
    raw = sorted((T / name / "throw-raw").glob("*.png"), key=lambda q: int(q.stem))
    ims = [Image.open(f).convert("RGBA") for f in raw]
    start = Image.open(T / name / "throw-set/start.png").convert("RGBA")
    end = Image.open(T / name / "throw-set/end.png").convert("RGBA")
    sp, ep = start.load(), end.load()
    pil = [(x, y) for y in range(88) for x in range(88) if sp[x, y][3] and not ep[x, y][3]]
    box = (min(p[0] for p in pil), min(p[1] for p in pil), max(p[0] for p in pil) + 1, max(p[1] for p in pil) + 1)
    pillow = start.crop(box)
    # Before the hands take it (frame 3 for both), the pillow lying is the start picture's, to the px.
    for i in range(3):
        fp = ims[i].load()
        for y in range(box[1] - 1, min(88, box[3] + 1)):
            for x in range(box[0] - 1, min(88, box[2] + 1)):
                fp[x, y] = (0, 0, 0, 0)
        ims[i].alpha_composite(pillow, box[:2])
    # Where the pillow is as it leaves the hands, measured by hand in the frame before (88 px canvas): the girl's held
    # up in front of her hands in her frame 11; the boy's frame 10 is the generator's smear of it swung over his head,
    # and it goes on from the smear's leading end, in front of his head.
    rel = {"pj_boy": 11, "pj_girl": 12}[name]
    mid = {"pj_boy": (68, 26), "pj_girl": (68, 25)}[name]
    clip = Clip(ims + [end], k)
    info = dict(rel=rel, pillow=pillow.resize((round(pillow.width * k), round(pillow.height * k)), Image.NEAREST),
                lie=(((box[0] + box[2]) / 2) * k - clip.cx, ((box[1] + box[3]) / 2) * k - clip.low),
                held=(mid[0] * k - clip.cx, mid[1] * k - clip.low))
    return clip, info


def pillow_fight():
    bg = Image.open(SCR / "44.png").convert("RGBA")
    src = bg.copy()
    # the cart at 152.1 m taken out (it moves, in the pillow's way): the wall carried through from 96 px forward, from
    # just past the boy's door's frame (its right edge at 189 px) to past the cart's handle (231 px)
    for x in range(190, 233):
        for y in range(120, 206):
            bg.putpixel((x, y), src.getpixel((x - 96, y)))
    # both doors open: the leaf gone, its frame kept whole, the room dark (the door's picture is 34 x 74, stood by its
    # foot's middle; its leaf, outline and all, is x 4 to 29 and from row 4 down)
    for m in (151.6, 155.6):
        x0 = round(px("44", m) - 17)
        for y in range(FLOOR - 70, FLOOR):
            for x in range(x0 + 4, x0 + 30):
                bg.putpixel((x, y), (0x2E, 0x22, 0x2F, 255))
    boy, bi = kid_clip("pj_boy")
    girl, gi = kid_clip("pj_girl")
    kids = [dict(c=boy, i=bi, x=px("44", 151.6), flip=False, cheer=folder(T / "pj_boy/cheer", 0.72)),
            dict(c=girl, i=gi, x=px("44", 155.6), flip=True, cheer=folder(T / "pj_girl/cheer", 0.72))]
    STAND = len(boy.ims) - 1
    frames = []

    def at_kid(kd, off):
        dx, dy = off
        return (kd["x"] - dx if kd["flip"] else kd["x"] + dx), FLOOR + dy

    def frame(states, pil=None, extra=None):
        f = bg.copy()
        for kd, (what, i) in zip(kids, states):
            (kd["cheer"] if what == "cheer" else kd["c"]).put(f, i, kd["x"], kd["flip"])
        if extra:
            extra(f)
        if pil:
            im, x, y, ang, flip = pil
            im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
            im = im.rotate(-ang, expand=True)
            f.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
        frames.append(f)

    def exchange(h, bonk=None):
        o = 1 - h
        H, O = kids[h], kids[o]
        st = [None, None]
        st[o] = ("c", STAND)
        for _ in range(9):                # at the holder's toes 0.9 s
            st[h] = ("c", 0)
            frame(st, None, bonk["draw"] if bonk else None)
        x0, y0 = at_kid(H, H["i"]["held"])
        x1, y1 = at_kid(O, O["i"]["lie"])
        n, peak = 13, FLOOR - 80
        bow = (y0 + y1) / 2 - peak
        k, fly = 1, 0
        while True:
            st[h] = ("c", min(k, STAND))
            pil, done = None, False
            if k >= H["i"]["rel"]:
                fly += 1
                u = min(1, fly / n)
                x = x0 + (x1 - x0) * u
                y = y0 + (y1 - y0) * u - 4 * bow * u * (1 - u)
                if bonk and bonk["at"](x, y):
                    return x, y
                if u < 1:
                    pil = (H["i"]["pillow"], x, y, 90 * int(u * 8), H["flip"])
                else:
                    done = True
            frame(st, pil, bonk["draw"] if bonk else None)
            k += 1
            if done:
                return None

    exchange(0)
    exchange(1)
    # She is timed to come under the lob as it comes down to the girl's head height: the first frame of the third lob
    # (the boy's again) whose pillow is lower than her head, and she there then.
    x0, y0 = at_kid(kids[0], kids[0]["i"]["held"])
    x1, y1 = at_kid(kids[1], kids[1]["i"]["lie"])
    bow = (y0 + y1) / 2 - (FLOOR - 80)
    j = None
    for fly in range(1, 14):
        u = fly / 13
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 4 * bow * u * (1 - u)
        if u > 0.5 and y > FLOOR - 58:
            j = 9 + (kids[0]["i"]["rel"] - 1) + fly - 1
            break
    herx, tick = [round(x + 14 * (j + 1))], [0]
    print("44: she starts", herx[0] - 480, "px off the screen's right edge, to meet the pillow at", round(LEFT["44"] + x / 48, 2), "m")

    def draw(f):
        tick[0] += 1
        herx[0] -= 14
        her(f, HER_RUN[int(tick[0] * 1.4) % 8], herx[0], True)

    hit = exchange(0, dict(at=lambda x, y: abs(herx[0] - x) < 13 and FLOOR - 63 < y < FLOOR, draw=draw))
    if hit:
        print("44: bonked at", round(LEFT["44"] + herx[0] / 48, 2), "m")
        gx = herx[0]
        for i in range(26):
            frame([("cheer", min(i, 8)), ("c", STAND)], None, lambda f, i=i: gag(f, "pillow-sit", min(i, 10), gx, True, sink=3))
    else:
        print("44: she was never bonked")
    return frames


LEFT.update({"46": 184.0, "47": 203.0})
gags_sheet = Image.open(ROOT / "assets/sprites/gags.png").convert("RGBA")
gags_meta = json.load(open(ROOT / "assets/sprites/gags.json"))


def gcell(i):
    return gags_sheet.crop(((i % 17) * 128, (i // 17) * 128, (i % 17 + 1) * 128, (i // 17 + 1) * 128))


def wall_copy(bg, x0, x1, back, y0=110, y1=206):
    src = bg.copy()
    for x in range(x0, x1):
        for y in range(y0, y1):
            bg.putpixel((x, y), src.getpixel((x - back, y)))


def plumber():
    """46: he heaves on the wrench at the valve (the tell, 0.8 s), holds while the water gushes from the open panel's
    pipe (1.6 s), straightens (0.6 s), waits (1.5 s): the sprinkler's period of 4.5 s, its water drawn as the game's
    `Sprinkler` draws it, from the pipe's end, half a metre wide at the floor (`half` 20 px here)."""
    bg = Image.open(SCR / "46.png").convert("RGBA")
    wall_copy(bg, 190, 218, 96)                     # the cart at 188.2 m moves
    wall_copy(bg, 252, 280, 128)                    # and the small picture at 189.5 m
    piece = Image.open(ROOT / "assets/source/things/tries/deck4/pipe/piece.png").convert("RGBA")
    pl = round(px("46", 188.458))
    bg.alpha_composite(piece.crop((0, 0, piece.width, piece.height - 1)), (pl, FLOOR - (piece.height - 1)))
    push = [Image.open(T / f"plumber/push/{i}.png").convert("RGBA") for i in range(12)]
    ox, oy = pl - 44, FLOOR - 1 - 90                # the set's valve left at 44, its foot row 90
    wx, top, half = pl + 74, FLOOR - (piece.height - 1) + 11, 20
    frames = []
    for n in range(90):
        t = (n / 10) % 4.5
        if t < 0.8:
            k, phase = min(6, int(t / 0.8 * 7)), "tell"
        elif t < 2.4:
            k, phase = 6, "on"
        elif t < 3.0:
            k, phase = min(11, 7 + int((t - 2.4) / 0.6 * 5)), "off"
        else:
            k, phase = 0, "off"
        f = bg.copy()
        f.alpha_composite(push[k], (ox, oy))
        if phase == "on":
            d = ImageDraw.Draw(f)
            ms = n * 100
            for i in range(22):
                kk = (i * 0.618034) % 1
                spread = (kk * 2 - 1) * half
                q = ((ms * 0.42 + i * 53) % 112) / 112
                x, y = round(wx + spread * (0.25 + 0.75 * q)), round(top + q * (FLOOR - top))
                d.rectangle((x, y, x, y + 2), fill=(0x8F, 0xD3, 0xFF))
                d.rectangle((x, y + 3, x, y + 5), fill=(0x4D, 0x9B, 0xE6))
                d.point((x, y), fill=(255, 255, 255))
            for i in range(6):
                x = wx - half + ((ms * 0.11 + i * 41) % (half * 2))
                yy = FLOOR - 2 - ((ms // 70 + i) % 2)
                d.rectangle((x, yy, x + 1, yy), fill=(0x8F, 0xD3, 0xFF))
        frames.append(f)
    return frames


def officer():
    """47: the swinging door mirrored (it slams her walking aft, as the plan has it; the game's own slams her walking
    forward), the officer half dressed in the doorway while it is open (`People.doorway`: cut to 14 px each side, 72 up),
    his idle at 8 a second. First she runs aft into it: 13a, slammed flat and sliding down (its clips mirrored). Then
    she comes forward, the pills' way: it waits until she is past and bursts open behind her, he looks out after her."""
    bg = Image.open(SCR / "47.png").convert("RGBA")
    dx_ = px("47", 207.6)
    # the sticker door at 207.6 m goes (the swinging door takes its place): the wall carried through, the plain shut door
    wall_copy(bg, round(dx_) - 18, round(dx_) + 19, 96)
    shut = atlas("door-cabin-bg").transpose(Image.FLIP_LEFT_RIGHT)
    bg.alpha_composite(shut, (round(dx_) - 17, FLOOR - 74))
    idle = [Image.open(T / f"watch_late/idle-half-raw/{i}.png").convert("RGBA") for i in range(4)]
    m = gags_meta
    burst = [gcell(i) for i in m["anims"]["door-burst"][1:]]
    squash = [gcell(i) for i in m["anims"]["door-squash"][1:]]
    slide = [gcell(i) for i in m["anims"]["door-slide"][1:]]
    ox = 127 - m["door"]["x"]                       # the cell's column on the door's middle, mirrored

    def door(f, cellim):
        f.alpha_composite(cellim.transpose(Image.FLIP_LEFT_RIGHT), (round(dx_) - ox, FLOOR - m["floor"]))

    def dark(f):
        ImageDraw.Draw(f).rectangle((round(dx_) - 14, FLOOR - 72, round(dx_) + 13, FLOOR - 3), fill=(0x2E, 0x22, 0x2F))

    def him(f, i, face):
        im = idle[i % 4]
        if face < 0:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        b = im.getbbox()
        cx = (b[0] + b[2]) / 2
        cell = Image.new("RGBA", f.size)
        cell.alpha_composite(im, (round(dx_ + 2 - cx), FLOOR - b[3]))
        mask = Image.new("L", f.size, 0)
        mask.paste(255, (round(dx_) - 14, FLOOR - 72, round(dx_) + 14, FLOOR))
        f.paste(cell, (0, 0), Image.composite(cell, Image.new("RGBA", f.size), mask).split()[3])

    frames = []
    # A: she runs aft (east) from forward of it; slammed as she is 22 to 38 px short of its middle
    hx, t = 120, 0
    while dx_ - hx > 30:
        t += 1
        hx += 14
        f = bg.copy()
        her(f, HER_RUN[int(t * 1.4) % 8], hx, False)
        frames.append(f)
    for n in range(16):                              # the squash at 13 a second, he out in the doorway, facing her
        k = min(len(squash) - 1, int(n * 1.3))
        f = bg.copy()
        dark(f)
        him(f, n, -1)
        if k < 1:
            her(f, HER_RUN[int(t * 1.4) % 8], hx, False)
        door(f, squash[k])
        frames.append(f)
    for n in range(4):                               # shut, 350 ms
        f = bg.copy()
        door(f, squash[-1])
        frames.append(f)
    for n in range(11):                              # her slide down the wall at 8 a second
        f = bg.copy()
        door(f, slide[min(len(slide) - 1, int(n * 0.8))])
        frames.append(f)
    for n in range(6):
        frames.append(frames[-1].copy())
    last = frames[-1]
    for a in (90, 170, 255):                         # back at her checkpoint, behind the fade
        frames.append(dimmed(last, a))
    for a in (170, 90):
        frames.append(dimmed(bg, a))
    # B: she comes forward from aft, the pills' way: past it, then it bursts open behind her
    hx, t = 470, 0
    bursting = None
    for n in range(48):
        t += 1
        hx -= 14
        f = bg.copy()
        if bursting is None and dx_ - hx > 24:         # she is clear of its swing
            bursting = n + 2
        if bursting is not None and n >= bursting:
            k = int((n - bursting) * 1.3)
            if k < len(burst):
                dark(f)
                him(f, n, -1)
                door(f, burst[k])
            else:
                door(f, burst[-1])
        if hx > -40:
            her(f, HER_RUN[int(t * 1.4) % 8], hx, True)
        frames.append(f)
        if bursting is not None and n > bursting + len(burst) / 1.3 + 5:
            break
    return frames


if __name__ == "__main__":
    import sys
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) > 1:
        for name in sys.argv[1:]:
            save({"46": "46-plumber", "47": "47-officer"}[name], {"46": plumber, "47": officer}[name]())
        sys.exit()
        # (Their doors' own middles: the cabin doors stand every 4 m from 3.6 m, so 87.6, 175.6 and 179.6 m, where the plan
    # said 87.7, 175.5 and 179.5.)
    save("49-minibar", walker("49", "minibar", "walk", 5.8, (85.2, 87.6), [87.6], 2, pause=10, ajar="stickers"))
    save("45-towels", walker("45", "towel_steward", "walk-mended", 4.2, (172.4, 180.4), [175.6, 179.6], 1))
    save("42-tourist", tourist())
    save("44-pillow-fight", pillow_fight())
