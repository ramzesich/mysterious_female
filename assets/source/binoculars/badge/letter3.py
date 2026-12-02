"""The badge's lettering set back in by hand: "GDAŃSKI KLUB MORSÓW" over the top of its ring, "1975" under, white, each
letter turned to its place on the circle (drawn 8 times larger, turned, read back where most of a pixel is ink)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FONTS = {"verdana": (r"C:/Windows/Fonts/verdanab.ttf", 9.5), "segoe": (r"C:/Windows/Fonts/segoeuib.ttf", 10), "tahoma": (r"C:/Windows/Fonts/tahomabd.ttf", 9.5), "trebuc": (r"C:/Windows/Fonts/trebucbd.ttf", 10),
         "ps2p": (r"C:/Users/ramze/Development/mysterious_female-fill-ship/assets/source/menu/PressStart2P-Regular.ttf", 8),
         "pz": (r"C:/Users/ramze/Development/mysterious_female-fill-ship/assets/source/pages/Pixelzone.ttf", 16)}
name = sys.argv[1] if len(sys.argv) > 1 else "ps2p"
path, size = FONTS[name]
K = 8
big = ImageFont.truetype(path, int(size * K))
small = ImageFont.truetype(path, int(size * K))
SMALL_K = K
src = np.asarray(Image.open("px-default.png").convert("RGBA")).astype(int)
H, W = src.shape[:2]
# the pin's circle, from its outer edge (where the pale ground meets the blue)
pale = src[..., :3].sum(2) > 650
ys, xs = np.nonzero(~pale)
cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
R = ((xs.max() - xs.min() + 1) + (ys.max() - ys.min() + 1)) / 4
print("centre", cx, cy, "r", R)
canvas = np.zeros((H * K, W * K), bool)
def glyph(ch):
    w = int(math.ceil(big.getlength(ch))) + 2 * K
    im = Image.new("L", (w, int(size * K * 2)), 0); d = ImageDraw.Draw(im)
    d.text((K, 0), ch, font=big, fill=255)
    a = np.asarray(im) > 127
    rows = np.nonzero(a.any(1))[0]
    return a, rows.min(), rows.max()
CAP = None
ACCENTS = []
def place(text, mid_deg, radius, top_out=True, track=0.0):
    """Letters along the circle: `mid_deg` the text's middle (90 the top, math angles, y up), `radius` of the letters'
    middle; top_out: their tops toward the rim (the top text), else toward the centre (the bottom text, read upright)."""
    adv = [small.getlength(c) / SMALL_K + track for c in text]
    total = sum(adv)
    ang_total = total / radius
    a0 = math.radians(mid_deg) + (ang_total / 2 if top_out else -ang_total / 2)
    s = 0.0
    for c, av in zip(text, adv):
        if c == " ":
            s += av; continue
        theta = a0 - (s + av / 2) / radius * (1 if top_out else -1)
        s += av
        if c in "ŃÓ": ACCENTS.append((theta, radius, top_out))
        g, top, bot = glyph(c)
        gh = g.shape[0]
        # the letter's own middle: the font's cap band (its top to its baseline) for every letter alike
        img = Image.fromarray((g * 255).astype(np.uint8))
        rot = (math.degrees(theta) - 90) if top_out else (math.degrees(theta) + 90)
        # turn round the point at the cap band's middle
        cyl = (capTop + capBot) / 2
        cxl = g.shape[1] / 2
        img = img.rotate(rot, resample=Image.BILINEAR, center=(cxl, cyl), expand=False, fillcolor=0)
        # where that point lands on the canvas
        px = (cx + radius * math.cos(theta)) * K
        py = (cy - radius * math.sin(theta)) * K
        a = np.asarray(img) > 127
        ox, oy = int(round(px - cxl)), int(round(py - cyl))
        y0, x0 = max(0, oy), max(0, ox)
        y1, x1 = min(canvas.shape[0], oy + a.shape[0]), min(canvas.shape[1], ox + a.shape[1])
        canvas[y0:y1, x0:x1] |= a[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
_, capTop, capBot = glyph("H")
ring_mid = float(sys.argv[2]) if len(sys.argv) > 2 else R - 6.5
place("GDAŃSKI KLUB MORSÓW", 90, ring_mid, True, float(sys.argv[3]) if len(sys.argv) > 3 else 0)
place("1975", 270, ring_mid, False, 0)
cov = canvas.reshape(H, K, W, K).mean((1, 3))
ink = cov >= float(sys.argv[4]) if len(sys.argv) > 4 else cov >= 0.45
for theta, radius, top_out in ACCENTS:
    # an acute: two pixels rising to the right, a pixel over the cap's top, turned with the letter
    half = (capBot - capTop) / K / 2
    ux, uy = math.cos(theta), -math.sin(theta)            # out from the centre (the letter's up)
    tx, ty = math.sin(theta), math.cos(theta)              # along the text, left to right
    for along, up in ((0.0, half + 1.2), (1.0, half + 2.2)):
        x = cx + radius * math.cos(theta) + ux * up + tx * along
        y = cy - radius * math.sin(theta) + uy * up + ty * along
        ink[int(math.floor(y)), int(math.floor(x))] = True
out = src.copy()
out[ink, :3] = (244, 246, 250)
o = Image.fromarray(out.astype(np.uint8))
o.save(f"lettered-{name}.png")
o.resize((W * 5, H * 5), Image.NEAREST).save(f"lettered-{name}-x5.png")
