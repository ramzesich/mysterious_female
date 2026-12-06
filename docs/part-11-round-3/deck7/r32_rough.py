"""Row 32 made over, the moving rough (2026-12-06; the user: people in the club chairs facing us, one at the forward
table, two at the aft one; a waiter serving cocktails between them, his back to us while he serves). Stand-ins only:
the theatre's audience (aud_gent, aud_lady, aud_popcorn) out of their red seats, deck 5's waiter walking, Magnum's
barman's back for the serve. Over r32-bg1x.png (r32_spot.py). Into r32-rough.gif and r32-rough.png (2x).

    python docs/part-11-round-3/deck7/r32_rough.py"""
import colorsys
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BG = Image.open(HERE / "r32-bg1x.png").convert("RGB")
SHEET = Image.open(ROOT / "assets/sprites/people.png").convert("RGBA")
META = json.loads((ROOT / "assets/sprites/people.json").read_text(encoding="utf8"))
CELL, COLS, PPL = META["cell"], META["cols"], META["people"]
PX, FLOOR = 48, 136                 # px a metre; the floor's row in the background
L = 116.0
x = lambda m: round((m - L) * PX)   # noqa: E731


def cell(i, flip=False):
    c = SHEET.crop(((i % COLS) * CELL, (i // COLS) * CELL, (i % COLS + 1) * CELL, (i // COLS + 1) * CELL))
    return c.transpose(Image.FLIP_LEFT_RIGHT) if flip else c


def unchair(im):
    """The audience's red seat taken out (the stand-in's own chair)."""
    im = im.copy()
    px = im.load()
    for yy in range(im.height):
        for xx in range(im.width):
            r, g, b, a = px[xx, yy]
            if not a:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if (h < 0.03 or h > 0.93) and s > 0.45 and r > 70:
                px[xx, yy] = (0, 0, 0, 0)
    bb = im.getbbox()
    return im, bb


def put(frame, im, cx, lift=0):
    bb = im.getbbox()
    frame.alpha_composite(im, (cx - CELL // 2, FLOOR - bb[3] - lift))


def wash(im, k=0.08, wall=(88, 56, 40)):
    im = im.copy()
    px = im.load()
    for yy in range(im.height):
        for xx in range(im.width):
            r, g, b, a = px[xx, yy]
            if a:
                px[xx, yy] = (round(r + (wall[0] - r) * k), round(g + (wall[1] - g) * k), round(b + (wall[2] - b) * k), a)
    return im


SITTERS = [(120.7, PPL["aud_gent"]["front"]), (125.1, PPL["aud_lady"]["front"]), (126.1, PPL["aud_popcorn"]["front"])]
ARM = 6                               # the club chair's arm, px each side, drawn again over the sitter
HALF = 14
WALK = PPL["waiter"]["anims"]["walk"]
BACK = PPL["barman"]["back"]
SPEED, SERVE, FPS = 1.5, 3.0, 8
T_WALK = (125.6 - 121.2) / SPEED
LOOP = 2 * (SERVE + T_WALK)


def waiter(t):
    t %= LOOP
    if t < SERVE:
        return 121.2, None, False
    t -= SERVE
    if t < T_WALK:
        return 121.2 + SPEED * t, WALK[int(t * FPS) % len(WALK)], False
    t -= T_WALK
    if t < SERVE:
        return 125.6, None, True
    t -= SERVE
    return 125.6 - SPEED * t, WALK[int(t * FPS) % len(WALK)], True


def main():
    base = BG.convert("RGBA")
    for m, f in SITTERS:
        im, _ = unchair(cell(f))
        put(base, im, x(m))
        cx = x(m)
        for x0, x1 in ((cx - HALF, cx - HALF + ARM), (cx + HALF - ARM, cx + HALF)):
            base.paste(BG.crop((x0, FLOOR - 22, x1, FLOOR)), (x0, FLOOR - 22))
    frames = []
    for k in range(int(LOOP * 10)):
        f = base.copy()
        m, w, back = waiter(k / 10)
        if w is None:
            put(f, wash(cell(BACK)), x(m))          # serving: his back to us, washed as the place's props
        else:
            put(f, cell(w, flip=back), x(m), lift=-1)
        f = f.convert("RGB")
        frames.append(f.resize((f.width * 2, f.height * 2), Image.NEAREST))
    frames[0].save(HERE / "r32-rough.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    strip = Image.new("RGB", (frames[0].width, frames[0].height * 3 + 20), (255, 255, 255))
    for i, t in enumerate((1.0, SERVE + T_WALK / 2, SERVE + T_WALK + 1.0)):
        strip.paste(frames[int(t * 10)], (0, i * (frames[0].height + 10)))
    strip.save(HERE / "r32-rough.png")
    print(len(frames), strip.size)


if __name__ == "__main__":
    main()
