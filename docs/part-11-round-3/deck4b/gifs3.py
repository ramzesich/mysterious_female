"""Deck 4's 46 and 47 made over (the user, 2026-11-30), their preview GIFs, as gifs2.py's: the game's own screen of the
spot (screens.py; the floor on row 200), 10 frames a second, at 2x, and a sheet of every frame.

- 46, the electrician (the plumber dropped): the power board on the wall at 189.0 to 189.5 m with no pole ("mounted onto
  the wall"), he in front of it with his back to us, both washed 20% ("a little bit washed"). A cycle of 3.5 s: the
  tell 0.8 s (his flinch, a crackle of a few sparks at the board), the burst 1.2 s (sparks out of the board over
  188.3 to 190.2 m, falling to the floor), quiet 1.5 s (his work, the arm at the board). She runs in at the burst:
  the shock (her new gag: stiff and trembling, her picture flickering, then down to sit, the frizzed hair smoking, the
  dazed loop); her checkpoint behind a fade. Then she comes again, stops short as the tell starts, waits the burst out,
  runs through in the quiet. He never bounces her.
- 47, the housekeeper (the officer dropped): between the sticker door at 207.6 m and the plain one at 211.6 m. Each
  door opens a little (the game's ajar pictures) as she reaches it; she turns her back to it and is in; it shuts; 2 s
  later it opens, she comes out and runs back the same way, the heap in her arms both ways. Her run at 14 a second,
  6.5 px a frame by her planted foot (90 px/s). First Bumbusik hops over her, timed, and runs on; then she meets her
  head-on and is spun (9a, the jogger's, from her run's phase), the housekeeper running on.
"""
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

import gifs2 as g

ROOT = g.ROOT
T = g.T
FLOOR = g.FLOOR
WALL = (233, 223, 204)
S46, S47 = 184.0, 203.0


def px(left, m):
    return (m - left) * 48


def wash(im, k=0.2, to=WALL):
    out = im.copy()
    p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, gg, b, a = p[x, y]
            if a:
                p[x, y] = (round(r * (1 - k) + to[0] * k), round(gg * (1 - k) + to[1] * k), round(b * (1 - k) + to[2] * k), a)
    return out


def frames_of(folder, n):
    return [Image.open(folder / f"{i}.png").convert("RGBA") for i in range(n)]


def put_mid(f, im, x, flip=False, dy=0):
    """A figure by its first frame's middle (cx given by the caller's clip), its lowest row on the floor."""
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    b = im.getbbox()
    f.alpha_composite(im, (round(x - im.width / 2), FLOOR - b[3] + dy))


def negative(im):
    """The shock's flicker: her picture in two electric blues by its lightness (dark navy to bright cyan), a 1 px
    yellow halo round her shape; on the pale wall a lighter picture of her read as a ghost."""
    out = Image.new("RGBA", im.size)
    p, q = im.load(), out.load()
    lo, hi = (22, 28, 92), (110, 214, 255)
    for y in range(im.height):
        for x in range(im.width):
            r, gg, b, a = p[x, y]
            if a:
                l = min(1, (0.3 * r + 0.59 * gg + 0.11 * b) / 200)
                q[x, y] = tuple(round(lo[i] + (hi[i] - lo[i]) * l) for i in range(3)) + (255,)
            elif any(0 <= x + dx < im.width and 0 <= y + dy < im.height and p[x + dx, y + dy][3]
                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                q[x, y] = (255, 240, 120, 255)
    return out


SPARK = [(255, 255, 255), (255, 246, 160), (255, 208, 64), (240, 140, 40)]


def sparks(d, t, ox, oy, n, half, life=0.55, seed=0, until=99):
    """A fountain of sparks from (ox, oy): each born on its own phase, thrown out at up to `half` px a 0.55 s to either
    side and up a little, falling under gravity to the floor, drawn as a short streak (a white head, a yellow tail)."""
    G = 900
    for i in range(n):
        k = (i * 0.618034 + seed * 0.3) % 1
        age = (t + k * life) % life
        if t - age < 0 or t - age > until:            # born before the burst or after it
            continue
        side = -1 if i % 2 else 1
        vx = side * (40 + 80 * ((i * 0.37) % 1)) * half / 46
        vy = -40 - 130 * ((i * 0.71) % 1)
        sx = ox + side * (11 + (i * 5) % 6)               # out of the opening's either side of him
        sy = oy - (i * 7) % 14
        x = sx + vx * age
        y = sy + vy * age + G / 2 * age * age
        if y > FLOOR - 1:
            if y < FLOOR + 30:                         # a spark that lands sputters a moment on the floor
                d.point((round(x), FLOOR - 1), fill=SPARK[2])
            continue
        wy = vy + G * age
        sp = max(1, (vx * vx + wy * wy) ** 0.5)
        tx, ty = x - vx / sp * 4, y - wy / sp * 4
        d.line((round(tx), round(ty), round(x), round(y)), fill=SPARK[3 if i % 3 == 0 else 2])
        hx, hy = x - vx / sp * 1.5, y - wy / sp * 1.5
        d.line((round(hx), round(hy), round(x), round(y)), fill=SPARK[1])
        d.point((round(x), round(y)), fill=SPARK[0])


GLOW, CORE = (70, 128, 255), (255, 255, 255)


def bolt(d, p0, p1, rng, amp=5, branch=True):
    """A discharge from p0 to p1: a jagged line, its points pushed across the way by up to `amp` px (less at the ends),
    a blue glow a px either side of a pale core, white at a few of its knees; now and then a short branch off it."""
    (x0, y0), (x1, y1) = p0, p1
    L = max(1, math.hypot(x1 - x0, y1 - y0))
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    n = max(3, int(L / 6))
    pts = []
    for i in range(n + 1):
        k = i / n
        off = 0 if i in (0, n) else rng.uniform(-amp, amp) * math.sin(math.pi * k) ** 0.5
        pts.append((round(x0 + (x1 - x0) * k + nx * off), round(y0 + (y1 - y0) * k + ny * off)))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line([(x + dx, y + dy) for x, y in pts], fill=GLOW)
    d.line(pts, fill=CORE)
    for q in pts[1:-1:2]:
        d.point(q, fill=(255, 255, 255))
    if branch and n > 4:
        i = rng.randint(2, n - 2)
        bx, by = pts[i]
        bolt(d, (bx, by), (bx + rng.randint(-10, 10), by + rng.randint(4, 12)), rng, amp=3, branch=False)
    return pts


def discharge(d, t, mid, z0, z1, top, bottom):
    """The burst: two or three bolts each frame out of the board's open edges either side of him, to the floor across
    [z0, z1] or to the handrail, drawn anew every frame (the flicker)."""
    rng = random.Random(int(t * 1000))
    for i in range(rng.choice((2, 3, 3))):
        side = -1 if (i + int(t * 10)) % 2 else 1
        src = (mid + side * 12, rng.randint(top, bottom))
        if rng.random() < 0.3:
            dst = (mid + side * rng.randint(18, 40), FLOOR - 33)          # the handrail
        else:
            dst = (rng.randint(z0, mid - 14) if side < 0 else rng.randint(mid + 14, z1), FLOOR - 1)
        bolt(d, src, dst, rng)
        d.point((dst[0] - 1, dst[1]), fill=CORE); d.point((dst[0] + 1, dst[1]), fill=CORE)


def crackle(d, t, x0, x1, y0, y1, n=3):
    """Small electric arcs: zigzags of three strokes, pale blue with a white core, at places that change every frame."""
    f = int(t * 10)
    for i in range(n):
        h = (f * 7 + i * 13) % 17
        side = x0 if (f + i) % 2 else x1
        x = side + (h % 5) - 2
        y = y0 + (h * 11 + i * 29) % max(1, y1 - y0)
        pts = [(x, y)]
        for j in range(3):
            x += (-2 if (h + j) % 2 else 2) * (1 if side == x1 else -1) + (1 if side == x1 else -1)
            y += 2 + (h + j) % 2
            pts.append((x, y))
        d.line(pts, fill=(150, 220, 255))
        for q in pts[1:3]:
            d.point(q, fill=(255, 255, 255))


def electrician():
    bg = Image.open(g.SCR / "46.png").convert("RGBA")
    g.wall_copy(bg, 190, 218, 96)                   # the cart at 188.2 m moves
    g.wall_copy(bg, 252, 280, 128)                  # and the small picture at 189.5 m
    board = Image.open(ROOT / "assets/source/things/tries/deck4/board/piece-w20.png").convert("RGBA")
    bx = round(px(S46, 186.5 + 119 / 48))           # the piece's left, at canvas x 119 of the 186.5 m canvas
    bg.alpha_composite(board, (bx, FLOOR - (150 - 72)))
    mid = bx + 1 + 13                               # the cabinet's middle (its x 120 to 146)
    E = T / "electrician"
    work = [wash(im) for im in frames_of(E / "work-raw", 8)]
    flinch = [wash(im) for im in frames_of(E / "flinch-raw", 8)]
    shock = frames_of(ROOT / "assets/source/her/shock/raw-a", 17)
    dazed = frames_of(ROOT / "assets/source/her/shock/dazed-raw", 8)
    PERIOD, TELL, BURST = 3.5, 0.8, 1.2
    Z0, Z1 = round(px(S46, 188.3)), round(px(S46, 190.2))

    def phase(t):
        c = t % PERIOD
        return ("tell", c) if c < TELL else ("burst", c - TELL) if c < TELL + BURST else ("quiet", c - TELL - BURST)

    def scene(t):
        f = bg.copy()
        ph, c = phase(t)
        im = flinch[min(7, int(c * 10))] if ph == "tell" else work[int(t * 8) % 8]
        put_mid(f, im, mid)
        d = ImageDraw.Draw(f)
        oy = FLOOR - 58
        if ph == "tell":
            crackle(d, t, mid - 12, mid + 12, FLOOR - 75, FLOOR - 46, n=3)
        elif ph == "burst":
            discharge(d, t, mid, Z0, Z1, FLOOR - 74, FLOOR - 44)
            crackle(d, t * 1.7, mid - 13, mid + 13, FLOOR - 76, FLOOR - 40)
        return f, ph

    frames = []
    t = 0.0
    # A: she runs aft into the burst
    t0 = 2 * PERIOD + TELL + 0.15 - (Z0 + 40) / 140
    hx = -40
    while t < t0:
        frames.append(scene(t)[0]); t += 0.1
    n = 0
    while True:
        f, ph = scene(t)
        if ph == "burst" and Z0 <= hx + 8 <= Z1:
            break
        g.her(f, g.HER_RUN[int(n * 1.4) % 8], hx, False)
        frames.append(f); t += 0.1; hx += 14; n += 1
    # the shock: her frames at 12 a second, the trembling ones flickering (every other frame washed toward white),
    # a few sparks round her
    k = 1.0
    while k < 17:
        f, ph = scene(t)
        i = int(k)
        im = shock[i]
        if 2 <= i <= 13 and int(t * 10) % 2 == 0:
            im = negative(im)
        # (seated, from frame 15 of the clip and in her dazed loop, 2 px lower: the user, 2026-11-30, "When she sits
        # down, move her two pixels down"; in the game the gag's `sits`)
        g.her(f, im, hx, False, up=-2 if i >= 15 else 0)
        if 2 <= i <= 13:
            dd = ImageDraw.Draw(f)
            bolt(dd, (mid - 12, FLOOR - 60), (round(hx) + 8, FLOOR - 40), random.Random(int(t * 1000) + 7))   # into her
            crackle(dd, t, round(hx) - 14, round(hx) + 14, FLOOR - 62, FLOOR - 10)
        frames.append(f); t += 0.1; k += 1.2
    for j in range(16):
        f, _ = scene(t)
        g.her(f, dazed[int(j * 0.8) % 8], hx, False, up=-2)
        frames.append(f); t += 0.1
    last = frames[-1]
    for a in (90, 170, 255):
        frames.append(g.dimmed(last, a)); t += 0.1
    # B: she comes again, reaches the sparks' edge 0.3 s into a burst, stops, waits it out, runs through in the quiet
    stop = Z0 - 22
    run_in = (2 + math.ceil((stop + 40) / 14)) * 0.1                    # the fade's two frames and her run, in frames
    tb = (math.floor((t + run_in) / PERIOD) + 1) * PERIOD + TELL      # the next burst's start she can meet
    t = tb + 0.4 - run_in                                              # (behind the black)
    for a in (170, 90):
        frames.append(g.dimmed(scene(t)[0], a)); t += 0.1
    hx, n = -40, 0
    while True:
        f, ph = scene(t)
        if hx >= stop:
            break
        hx = min(hx + 14, stop) if not (hx >= stop) else hx
        g.her(f, g.HER_RUN[int(n * 1.4) % 8] if hx < stop else g.HER_STAND, hx, False)
        frames.append(f); t += 0.1; n += 1
    while scene(t)[1] != "quiet":
        f, _ = scene(t)
        g.her(f, g.HER_STAND, hx, False)
        frames.append(f); t += 0.1
    for _ in range(3):                                # she sees it stop
        f, _ = scene(t)
        g.her(f, g.HER_STAND, hx, False)
        frames.append(f); t += 0.1
    while hx < 500:
        f, _ = scene(t)
        hx += 14; n += 1
        g.her(f, g.HER_RUN[int(n * 1.4) % 8], hx, False)
        frames.append(f); t += 0.1
    return frames


def housekeeper():
    DT = 0.07                                          # 70 ms a frame: her run's 14 a second, one frame each
    bg = Image.open(g.SCR / "47.png").convert("RGBA")
    H = T / "housekeeper"
    run = frames_of(H / "run-d", 8)            # (run-a passed through her standing pose each stride: "her legs move funnily")
    back = Image.open(H / "back-1.png").convert("RGBA")
    DA, DB = px(S47, 207.6), px(S47, 211.6)
    AJ = {DA: g.AJAR["stickers"], DB: g.AJAR["door-cabin-ajar-bg"]}
    V = 6.0                                            # px a GIF frame: her planted foot's slide, a frame of hers a GIF frame

    # Her schedule as a function of time: (x, what) with what 'out' (inside, unseen), 'run' (dir), 'turn' (back at
    # the door), the doors open while she goes through.
    legs = []
    t = 0.0
    x, d = DA, 1
    seq = []
    for _ in range(4):
        tgt = DB if d > 0 else DA
        seq.append(("open", 0.3, x))                   # her door opens a little
        dur = abs(tgt - x) / (V / DT)
        seq.append(("run", dur, x, tgt))
        seq.append(("turn", 0.3, tgt))                 # at the next door, her back to us, it opens
        seq.append(("in", 2.0, tgt))
        x, d = tgt, -d
    T_TOTAL = sum(s[1] for s in seq)

    def where(t):
        t %= T_TOTAL
        for s in seq:
            if t < s[1]:
                return s, t
            t -= s[1]
        return seq[-1], 0

    def scene(t):
        f = bg.copy()
        s, c = where(t)
        info = None
        if s[0] == "open":
            f.alpha_composite(AJ[s[2]], (round(s[2]) - 17, FLOOR - 74))
        elif s[0] == "run":
            x0, x1 = s[2], s[3]
            x = x0 + (x1 - x0) * c / s[1]
            if c < 0.25:                               # her door still ajar behind her as she leaves it
                f.alpha_composite(AJ[x0], (round(x0) - 17, FLOOR - 74))
            if s[1] - c < 0.25:
                f.alpha_composite(AJ[x1], (round(x1) - 17, FLOOR - 74))
            put_mid(f, run[int(round(t / DT)) % 8], x, flip=x1 < x0)
            info = (x, 1 if x1 > x0 else -1)
        elif s[0] == "turn":
            f.alpha_composite(AJ[s[2]], (round(s[2]) - 17, FLOOR - 74))
            if c < 0.2:
                put_mid(f, back, s[2])
            info = (s[2], 0)
        elif s[0] == "in" and c < 0.3:
            f.alpha_composite(AJ[s[2]], (round(s[2]) - 17, FLOOR - 74))
        return f, info

    frames = []
    t = 0.0
    while t < T_TOTAL / 2 - 0.05:                       # one round alone
        frames.append(scene(t)[0]); t += DT
    # A: Bumbusik comes aft (east) as she runs forward (west) to the sticker door; a hop over her
    #    (v 350, g 900: 0.78 s in the air, her feet 68 px up at the top), taken when they are 70 px apart.
    hx, n, air = -40, 0, None
    tA = t
    # start her so that they meet in the middle of the housekeeper's run back
    while True:
        s, c = where(t)
        if s[0] == "run" and s[3] < s[2]:
            break
        frames.append(scene(t)[0]); t += DT
    while True:
        f, info = scene(t)
        if info is None and air is None and hx > 60:
            pass
        if air is None and info and info[1] < 0 and info[0] - hx <= 95:
            air = 0.0
        up = 0
        if air is not None:
            up = max(0, 350 * air - 450 * air * air)
            im = g.HER_JUMP["rise" if air < 0.3 else "apex" if air < 0.48 else "fall"] if up > 0 else g.HER_RUN[int(n * 14 * DT) % 8]
            air = air + DT if up > 0 or air < 0.1 else None
        else:
            im = g.HER_RUN[int(n * 14 * DT) % 8]
        g.her(f, im, hx, False, up=up)
        frames.append(f); t += DT; hx += 140 * DT; n += 1
        if hx > 520:
            break
    last = frames[-1]
    # B: she comes from aft (forward, west) as the housekeeper runs aft out of the sticker door: they meet head-on in
    #    the middle, and she is spun (9a, the jogger's, from her run's phase, mirrored); the housekeeper runs on
    gm = g.gags_meta
    x0s, x1s = gm["jog"]["spin"]
    while True:
        s_, c = where(t)
        if s_[0] == "run" and s_[3] > s_[2]:
            break
        f, _ = scene(t)
        frames.append(f); t += DT
    hx, n = 520, 0
    while True:
        f, info = scene(t)
        if info and info[1] > 0 and hx - info[0] < 26:
            break
        g.her(f, g.HER_RUN[int(n * 14 * DT) % 8], hx, True)
        frames.append(f); t += DT; hx -= 140 * DT; n += 1
    ph = int(n * 14 * DT) % 8
    tag = ph if ph % 2 else (ph + 1) % 8
    clip = [g.gcell(i).transpose(Image.FLIP_LEFT_RIGHT) for i in gm["anims"][f"jog-spin{tag}"]]
    k = 0.0
    while k < len(clip):
        f, _ = scene(t)
        f.alpha_composite(clip[int(k)], (round(hx - (127 - x0s)), FLOOR - gm["floor"]))
        frames.append(f); t += DT; k += 12 * DT
    sx = hx - (x1s - x0s)
    dz = [g.cell(g.her_sheet, g.her_meta, i) for i in g.her_meta["anims"]["dazed-sit"]]
    for j in range(21):
        f, _ = scene(t)
        g.her(f, dz[1 + int(j * DT * 8) % (len(dz) - 1)], sx, True)
        frames.append(f); t += DT
    last = frames[-1]
    for a in (90, 170, 255):
        frames.append(g.dimmed(last, a))
    return frames


def save(name, frames, ms):
    """gifs2.save at another frame length (a GIF counts in hundredths: 70 ms is exact)."""
    seq = [f.resize((f.width * g.Z, f.height * g.Z), Image.NEAREST).convert("RGB").convert("P", palette=Image.ADAPTIVE) for f in frames]
    seq[0].save(g.OUT / f"{name}.gif", save_all=True, append_images=seq[1:], duration=ms, loop=0)
    w, h = frames[0].size
    per = 8
    sheet = Image.new("RGB", (per * w, ((len(frames) + per - 1) // per) * (h + 12)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, f in enumerate(frames):
        x, y = (k % per) * w, (k // per) * (h + 12)
        sheet.paste(f.convert("RGB"), (x, y + 12))
        d.text((x + 2, y), str(k), fill=(0, 0, 0))
    sheet.save(g.OUT / f"{name}-sheet.png")
    print(g.OUT / f"{name}.gif", len(frames))


if __name__ == "__main__":
    import sys
    g.OUT.mkdir(exist_ok=True)
    which = sys.argv[1:] or ["46", "47"]
    if "46" in which:
        g.save("46-electrician", electrician())
    if "47" in which:
        save("47-housekeeper", housekeeper(), 70)
