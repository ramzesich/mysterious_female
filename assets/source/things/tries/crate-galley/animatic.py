"""(`spot.png`: the galley as the renderer draws it, halved, the crate hidden; its left wall at x 134, the floor row 164.)
The galley crate's break, for the review: its own pixels in pieces (two posts, six bits of plank) and a few
splinters, out in arcs from the dash's side, tumbling by quarter turns, down on the floor, faded; the two tangerines
out of it toward where she came from, a hop each, takeable after a wait. One clock (ms); every picture a function of it."""
import math, os, random
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).parent
T = Path(os.environ.get("TEMP", ".")) / "bumbusik-playtest" / "crate"
T.mkdir(parents=True, exist_ok=True)
CRATE = Image.open(HERE.parents[3] / "ship" / "crate-galley.png").convert("RGBA")
FRUIT = ['....K.KK..', '...KlKllK.', '..KollLK..', '.KoooooOK.', 'KoohhooOOK', 'KohoooooOK', 'KOoOoooOOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...']
FP = dict(K=(0x2e, 0x22, 0x2f), o=(0xfb, 0x6b, 0x1d), O=(0xea, 0x4f, 0x36), h=(0xfd, 0xcb, 0xb0), l=(0x23, 0x90, 0x63), L=(0x16, 0x5a, 0x4c))
TAN = Image.new("RGBA", (10, 10))
for y, r in enumerate(FRUIT):
    for x, c in enumerate(r):
        if c in FP: TAN.putpixel((x, y), FP[c] + (255,))
base = Image.open(HERE / "spot.png").convert("RGBA")
X0, FLOOR = 134, 164                    # the room's left wall, the floor row (exclusive)
CX = X0 + 18                            # the crate's middle
DIR = -1                                # her dash: to the left, into it from the galley's side
G, LIE, FADE = 900.0, 650, 250          # px/s², ms on the floor before the fade, the fade

rnd = random.Random(3)
boxes = [(0, 0, 4, 18), (16, 0, 20, 18)] + [(x, y, x + 6, y + 6) for x in (4, 10) for y in (0, 6, 12)]
pieces = []
for b in boxes:
    img = CRATE.crop(b)
    cx = X0 + 18 - 10 + (b[0] + b[2]) / 2
    pieces.append(dict(img=img, x=cx, y=FLOOR - 18 + b[3], vx=DIR * rnd.uniform(25, 85) if rnd.random() < 0.7 else -DIR * rnd.uniform(15, 45),
                       vy=-rnd.uniform(110, 200), spin=rnd.choice((-1, 1))))
wood = [(0xdd, 0xbe, 0x8a), (0xc5, 0x9e, 0x71), (0x69, 0x4c, 0x38), (0xa9, 0x7e, 0x55)]
for i in range(9):
    s = Image.new("RGBA", (rnd.choice((1, 2)), 1), wood[i % 4] + (255,))
    pieces.append(dict(img=s, x=CX + rnd.uniform(-6, 6), y=FLOOR - rnd.uniform(4, 14), vx=DIR * rnd.uniform(40, 130) * rnd.choice((1, 1, -0.6)),
                       vy=-rnd.uniform(140, 240), spin=0, speck=True))

def piece_at(p, ms):
    """(x of its middle, y of its foot, picture, alpha) at ms after the hit."""
    t = ms / 1000
    land = (-p["vy"] + math.sqrt(p["vy"] ** 2 + 2 * G * (FLOOR - p["y"]))) / G     # the time its foot reaches the floor
    img = p["img"]
    if t < land:
        x = p["x"] + p["vx"] * t
        y = p["y"] + p["vy"] * t + G * t * t / 2
        if p["spin"]:
            img = img.rotate(90 * (int(ms // 90) % 4) * p["spin"], expand=True)
    else:
        x = p["x"] + p["vx"] * land + p["vx"] * 0.15 * min(t - land, 0.12)   # a short slide
        y = FLOOR
        if p["spin"] and img.height > img.width:
            img = img.rotate(90, expand=True)                                # a post lies down
    x = max(X0 + img.width / 2 + 1, x)                                       # the wall stops it
    end = land * 1000 + (150 if p.get("speck") else LIE)
    a = 1.0 if ms < end else max(0.0, 1 - (ms - end) / FADE)
    return x, y, img, a, land

TANS = [(CX - DIR * 15, 60), (CX - DIR * 28, 300)]   # where each lands, when it leaves the crate (ms)
HOP, FLY, WAIT = 14, 380, 500                         # px up, ms in the air, ms on the floor before she can take it
def tan_at(i, ms):
    to, at = TANS[i]
    k = (ms - at) / FLY
    if k < 0: return None
    k = min(1, k)
    return CX + (to - CX) * k, FLOOR - 2 - HOP * math.sin(math.pi * k) + 2 * k

def frame(ms):
    im = base.copy()
    if ms < 0:
        im.alpha_composite(CRATE, (CX - 10, FLOOR - 18)); return im
    for p in pieces:
        x, y, img, a, _ = piece_at(p, ms)
        if a <= 0: continue
        if a < 1: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: round(v * a)))
        im.alpha_composite(img, (round(x - img.width / 2), round(y - img.height)))
    for i in range(2):
        p = tan_at(i, ms)
        if p: im.alpha_composite(TAN, (round(p[0]) - 5, round(p[1]) - 10))
    return im

box = (100, 112, 220, 170); K = 4
frames = [frame(ms).crop(box).resize(((box[2] - box[0]) * K, (box[3] - box[1]) * K), Image.NEAREST) for ms in range(-400, 1700, 50)]
frames[0].save(T / "break.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
last = max(piece_at(p, 0)[4] * 1000 + LIE + FADE for p in pieces)
print("frames", len(frames), "pieces gone by", round(last), "ms; tangerines takeable from", TANS[1][1] + FLY + WAIT, "ms")
moments = [0, 100, 200, 350, 500, 800, 1100, 1500]
W, H = frames[0].size
strip = Image.new("RGB", (W * 4, (H + 22) * 2), "white"); d = ImageDraw.Draw(strip)
for n, ms in enumerate(moments):
    x, y = (n % 4) * W, (n // 4) * (H + 22)
    strip.paste(frame(ms).crop(box).resize((W, H), Image.NEAREST).convert("RGB"), (x, y + 22)); d.text((x + 6, y + 5), f"{ms} ms", fill="black")
strip.save(T / "break-moments.png")
