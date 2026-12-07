"""Row 32, the waiter's gag, a moving rough (2026-12-07; the user: "he bounces her and his tray flies off on top of her
head, the glasses shatter on the floor"). No generations: her built bounce (10f: the mishaps' cart-bounce, placed as
`fallGag` places it), his side view stopped with his hand empty, his own tray and glasses moved by code, the shards
drawn. She runs at him from aft; into r32-gag.gif (2x, 50 ms a frame) and r32-gag.png (eight moments, 3x).

    python docs/part-11-round-3/deck7/r32_gag_rough.py"""
import json
import math

from PIL import Image, ImageDraw

import r32_rough as r
import r32_stops as s

SPR = r.ROOT / "assets/sprites"
HERM = json.loads((SPR / "her.json").read_text(encoding="utf8"))
HER = Image.open(SPR / "her.png").convert("RGBA")
GM = json.loads((SPR / "her-mishaps.json").read_text(encoding="utf8"))
GAG = Image.open(SPR / "her-mishaps.png").convert("RGBA")
HEADS = json.loads((SPR / "heads.json").read_text(encoding="utf8"))
WAIT = s.RAW / "waiter"
SIDE = Image.open(WAIT / "side.png").convert("RGBA")
WALK = [Image.open(WAIT / f"clips/walk-a/{i}.png").convert("RGBA") for i in range(1, 9)]
TRAYBOX, RED, GREEN = (38, 18, 52, 22), (39, 14, 45, 18), (45, 13, 52, 18)
TRAY = SIDE.crop(TRAYBOX)
for _y in range(TRAY.height):                # (the palm's skin out of the tray's crop)
    for _x in range(TRAY.width):
        p = TRAY.getpixel((_x, _y))
        if p[3] and p[0] > p[2] + 40:
            TRAY.putpixel((_x, _y), (0, 0, 0, 0))
GLASS = {n: Image.open(s.RAW / f"smash/{n}.png").convert("RGBA") for n in ("red", "green")}     # (whole, their legs too)
# (His hand empty as the tray flies: the user's own Paint edit, 2026-12-07, magenta #FF00FF empty; never written by a tool.)
EMPTY = Image.open(WAIT / "side-empty-by-hand.png").convert("RGBA")
EMPTY.putdata([(0, 0, 0, 0) if q[:3] == (255, 0, 255) else q for q in EMPTY.getdata()])
# (The head scratched as the tray flies off his hand, the user, 2026-12-07: scratch try B, 1 to 3 the hand going up, 4 to 16
# scratching, round again, 10 frames a second.)
SCRATCH = [Image.open(WAIT / f"clips/scratch-b/{i}.png").convert("RGBA") for i in range(17)]


def scratching(u):
    k = int(u * 10 + 1e-6)
    return SCRATCH[k] if k < 17 else SCRATCH[4 + (k - 4) % 13]


RUN_V, WALK_V, REACH, FPS = 140, 41, 27, 20
T0, LAND, SMASH, END = 0.6, 0.78, 0.55, 2.9     # the contact; after it, the tray on her head, the glasses on the floor
HX = r.x(122.7)                               # his middle at the contact


def cell(sheet, meta, i, c):
    cols = meta["cols"]
    return sheet.crop(((i % cols) * c, (i // cols) * c, (i % cols + 1) * c, (i // cols + 1) * c))


def arc(a, b, top, k):
    """From a to b by k (0 to 1), rising to `top` (px over the floor) on the way."""
    h0, h1 = r.FLOOR - a[1], r.FLOOR - b[1]
    up, dn = math.sqrt(max(0, top - h0)), math.sqrt(max(0, top - h1))
    u = k * (up + dn) - up
    return a[0] + (b[0] - a[0]) * k, r.FLOOR - (top - u * u)


SMASH_CLIP = {n: [Image.open(s.RAW / f"smash/{n}/{i}.png").convert("RGBA") for i in range(5)] for n in ("red", "green")}


def shards(f, x, t, name):
    """The generated smash (magnums-raw/smash, try A), 12 frames a second, its last frame lying on."""
    f.alpha_composite(SMASH_CLIP[name][min(4, int(t * 12))], (x - 24, r.FLOOR - 32 + 1))


def frame(base, t):
    f = base.copy()
    d = ImageDraw.Draw(f)
    u = t - T0
    hx = HX + min(0, u) * WALK_V
    px = HX + REACH + max(0, -u) * RUN_V
    w = WALK[int((u + 10) * 8) % 8] if u < 0 else EMPTY if u < 0.1 else scratching(u)
    f.alpha_composite(w, (round(hx) - 32, r.FLOOR - w.getbbox()[3] + 1))
    if u < 0:
        run = HERM["anims"]["run"]
        i = run[int((u + 10) * 14) % len(run)]
        im = cell(HER, HERM, i, 84).transpose(Image.FLIP_LEFT_RIGHT)
        f.alpha_composite(im, (round(px) - 42, r.FLOOR - 84 + 1))
        return f
    ids = GM["anims"]["cart-bounce"]
    k = min(len(ids) - 1, int(u * 10))
    im = cell(GAG, GM, ids[k], 112).transpose(Image.FLIP_LEFT_RIGHT)
    gx = round(px) + 18
    sink = 2 if k >= 3 else 0
    bonk = 1 if LAND <= u < LAND + 0.1 else 0            # (her head gives a px under it)
    f.alpha_composite(im, (gx - 56, r.FLOOR - 112 + sink + bonk))
    # Her head's top in the seated frame, turned: where the tray comes down.
    last = cell(GAG, GM, ids[-1], 112).transpose(Image.FLIP_LEFT_RIGHT)
    top = last.getbbox()[1]
    xs = [x for x in range(112) for y in range(top, top + 4) if last.getpixel((x, y))[3]]
    head = (gx - 56 + sum(xs) / len(xs), r.FLOOR - 112 + top + 2)
    start = (hx - 32 + (TRAYBOX[0] + TRAYBOX[2]) / 2, r.FLOOR - 61 + 19)
    if u < LAND:
        x, y = arc(start, (head[0], head[1]), 92, u / LAND)
        a = 360 * 2 * u / LAND
        im = TRAY.rotate(a, Image.NEAREST, expand=True)
    else:
        x, y = head[0], head[1] + bonk
        im = TRAY
    f.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
    for name, dest, peak, col in (("green", head[0] + 30, 84, (129, 193, 104)), ("red", hx - 22, 74, (204, 33, 60))):
        if u < SMASH:
            x, y = arc((start[0] + (4 if name == "green" else -3), start[1] - 4), (dest, r.FLOOR - 3), peak, u / SMASH)
            g = GLASS[name].rotate((-90 if name == "green" else 90) * int(u / 0.11), Image.NEAREST, expand=True)     # (by quarters: its own pixels)
            f.alpha_composite(g, (round(x - g.width / 2), round(y - g.height / 2)))
        else:
            shards(f, round(dest), u - SMASH, name)
    return f


def main():
    base = s.st.scene(None)
    # (The scene's own standing Bumbusik out of the rough: the wall and the floor behind her put back.)
    clean = s.st.t.bare()
    x0 = r.x(123.4) - 42
    base.paste(clean.crop((x0, 66, x0 + 84, r.FLOOR + 6)), (x0, 66))
    s.sitters(base)
    s.tables(base)
    n = int((T0 + END) * FPS)
    fr = [frame(base, i / FPS) for i in range(n)]
    crop = (r.x(120.2), 24, r.x(127.0), r.FLOOR + 7)
    out = [f.crop(crop).convert("RGB") for f in fr]
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in out]
    big[0].save(r.HERE / "r32-gag.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    picks = [T0 - 0.2, T0, T0 + 0.15, T0 + 0.3, T0 + 0.5, T0 + 0.65, T0 + 0.8, T0 + 1.6]
    c2 = (r.x(121.7), 30, r.x(124.9), r.FLOOR + 7)
    ims = [fr[int(t * FPS + 0.01)].crop(c2).convert("RGB") for t in picks]
    w, h = ims[0].size
    sh = Image.new("RGB", (4 * (w * 3 + 6), 2 * (h * 3 + 6)), (255, 255, 255))
    for i, im in enumerate(ims):
        sh.paste(im.resize((w * 3, h * 3), Image.NEAREST), ((i % 4) * (w * 3 + 6), (i // 4) * (h * 3 + 6)))
    sh.save(r.HERE / "r32-gag.png")
    print(sh.size, n)


if __name__ == "__main__":
    main()
