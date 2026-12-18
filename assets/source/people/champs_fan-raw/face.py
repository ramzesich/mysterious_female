"""Her shouting face, mended by hand once (blue eyes of one size, a row of teeth over the red: the generated mouth's black top row read as a moustache) and set by
her cap's place in every frame where she faces us. `mend(im)` gives the frame and where it went."""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
S, L, D, W, I, T, R, O = (206, 140, 109), (232, 161, 125), (180, 109, 81), (252, 252, 251), (48, 83, 154), (240, 236, 226), (200, 60, 80), (150, 84, 59)
ROWS = {55: (S, W, W, I, L, L, I, W, W, D), 56: (None, L, L, D, S, D, D, L, L, None), 57: (None, O, L, T, T, T, T, L, D, None), 58: (None, None, O, R, R, R, R, O, None, None), 59: (None, None, None, L, R, R, L, None, None, None)}
BASE = Image.open(H / "cheer.png").convert("RGBA"); CAP = (42, 46, 54, 53); FACE = (43, 53, 53, 61)
def face():
    f = BASE.copy()
    for y, r in ROWS.items():
        for k, c in enumerate(r):
            if c: f.putpixel((43 + k, y), (*c, 255))
    return f
FULL = face()
def mend(im, reach=(8, 34), cap_too=False):
    cap = [(x, y, BASE.getpixel((x, y))) for x in range(CAP[0], CAP[2]) for y in range(CAP[1], CAP[3])]; best = None
    for dx in range(-reach[0], reach[0] + 1):
        for dy in range(-reach[1], 24):
            s = 0
            for x, y, p in cap:
                q = im.getpixel((x + dx, y + dy)); s += 200 if bool(q[3]) != bool(p[3]) else min(200, sum(abs(a - b) for a, b in zip(p[:3], q[:3])))
            if best is None or s < best[0]: best = (s, dx, dy)
    s, dx, dy = best; o = im.copy()
    for y in range(FACE[1], FACE[3]):
        for x in range(FACE[0], FACE[2]): o.putpixel((x + dx, y + dy), FULL.getpixel((x, y)))
    if cap_too:     # (the landing's ragged cap: the whole of it)
        for y in range(45, 53):
            for x in range(42, 55): o.putpixel((x + dx, y + dy), FULL.getpixel((x, y)))
    return o, (round(s / len(cap)), dx, dy)
