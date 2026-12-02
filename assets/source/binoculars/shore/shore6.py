"""The shore: three redraws matched to the middle one row by row, joined on seams, cut to the sand's edge and the
pines' tops; the sky and the sea under it by rule, one waterline and a line of surf along it."""
import math, random
import numpy as np
from PIL import Image
from scipy import ndimage
P = [("gen-a2.png", 0), ("gen-b.png", 172), ("gen-c2.png", 344)]
W, H, WATER = 600, 80, 66          # the strip (y 100 to 180 of the whole picture); the sand's last row is WATER - 1
ims = [np.asarray(Image.open(f).convert("RGB")).astype(float) for f, _ in P]
xs = [x for _, x in P]
# One mean row by row: the outer pieces brought to the middle one's colours over their overlap.
for i, (lo, hi) in ((0, (172, 256)), (2, (344, 428))):
    a = ims[i][:, lo - xs[i]:hi - xs[i]]; b = ims[1][:, lo - 172:hi - 172]
    off = (b - a).mean(1, keepdims=True)                     # (H, 1, 3)
    ims[i] = np.clip(ims[i] + off, 0, 255)
def seam(L, R, lo, hi):
    cost = np.abs(L - R).sum(2); cost[:, :lo] = 1e9; cost[:, hi:] = 1e9
    acc = cost.copy(); back = np.zeros(cost.shape, int)
    for y in range(1, H):
        for x in range(cost.shape[1]):
            a, b = max(0, x - 1), min(cost.shape[1], x + 2)
            k = a + int(np.argmin(acc[y - 1, a:b])); acc[y, x] += acc[y - 1, k]; back[y, x] = k
    p = [int(np.argmin(acc[-1]))]
    for y in range(H - 1, 0, -1): p.append(back[y, p[-1]])
    return p[::-1]
canvas = np.zeros((H, W, 3)); canvas[:, :256] = ims[0]
for i, (lo, hi) in ((1, (30, 80)), (2, (8, 38))):
    ov0, ov1 = xs[i], xs[i - 1] + 256
    L0 = canvas[:, ov0:ov1].copy()
    p = seam(L0, ims[i][:, :ov1 - ov0], lo, hi)
    for y in range(H):
        canvas[y, ov0 + p[y]:xs[i] + 256] = ims[i][y, p[y]:]
        # (feathered over 8 px either side of the seam, so the two pieces' tones meet without a step)
        for k in range(-8, 9):
            c = p[y] + k
            if 0 <= c < ov1 - ov0:
                t = (k + 8.5) / 17
                canvas[y, ov0 + c] = L0[y, c] * (1 - t) + ims[i][y, c] * t
rgb = canvas.astype(np.uint8)
r, g, b = [canvas[..., k] for k in range(3)]
alpha = np.ones((H, W), bool)
# The water: from the first row in each column under the dunes where it turns to sea, gone; the sand carried down to
# the one waterline.
water = (b > r + 25) & (b > g - 5)
Y0 = []
for x in range(W):
    y0 = H
    while y0 > 40 and (water[y0 - 1, x] or (r[y0 - 1, x] > 225 and g[y0 - 1, x] > 235 and b[y0 - 1, x] > 240)): y0 -= 1
    Y0.append(y0)
    # (the sand carried down to the waterline by its own rows above, mirrored)
    for j in range(max(0, WATER - y0)): rgb[y0 + j, x] = rgb[y0 - 1 - j, x]
    alpha[WATER:, x] = False
# The left piece's wet edge and its two towels at the water (paler than the rest): its last sand rows taken from the
# middle piece's own, a stretch with nothing on it, laid along.
for x in range(0, 236):
    for y in range(WATER - 9, WATER):
        rgb[y, x] = rgb[y, 262 + (x % 110)]
import collections
print("first water row:", collections.Counter(Y0).most_common(8), min(Y0), max(Y0))
# The sky: light blue (and the clouds) joined to the top edge.
sky = ((b > r + 20) & (r + g + b > 470)) | ((r > 215) & (g > 225) & (b > 235))
lab, n = ndimage.label(sky)
top = set(lab[0][lab[0] > 0]) | set(lab[:, 0][lab[:, 0] > 0][:30]) | set(lab[:, -1][lab[:, -1] > 0][:30])
alpha &= ~np.isin(lab, list(top))
shore = np.dstack([rgb, alpha.astype(np.uint8) * 255])
Image.fromarray(shore, "RGBA").save("shore-cut6.png")
# The whole picture: the sky, the clouds, the shore, the sea, the surf.
SW, SH, TOP = 600, 320, 100
pic = Image.new("RGBA", (SW, SH))
px = pic.load()
def lerp(a, c, t): return tuple(round(a[i] + (c[i] - a[i]) * t) for i in range(3)) + (255,)
SKY_TOP, HAZE = (95, 184, 240), (205, 238, 255)
for y in range(SH):
    for x in range(SW):
        px[x, y] = lerp(SKY_TOP, HAZE, min(1, y / 150))
SRC = r"C:\Users\ramze\Development\mysterious_female-fill-ship\assets\source\sky\tries"
for name, x, y in (("mid-soft/2.png", 70, 30), ("mid-soft/6.png", 330, 56), ("between-soft/1.png", 470, 14)):
    pic.alpha_composite(Image.open(f"{SRC}/{name}").convert("RGBA"), (x, y))
pic.alpha_composite(Image.fromarray(shore, "RGBA"), (0, TOP))
d = pic.load()
SEA_FAR, SEA_NEAR = (150, 205, 238), (88, 164, 226)
rnd = random.Random(7)
y0 = TOP + WATER
for y in range(y0, SH):
    t = min(1, (y - y0) / 120)
    c = lerp(SEA_FAR, SEA_NEAR, t)
    for x in range(SW): d[x, y] = c
for i in range(1600):
    y = rnd.randint(y0 + 2, SH - 1); t = (y - y0) / (SH - y0)
    x = rnd.randint(0, SW - 1); ln = 1 + int(rnd.random() * (1 + 7 * t))
    for k in range(ln):
        if x + k < SW: d[x + k, y] = (225, 245, 255, 255) if rnd.random() < 0.8 else (255, 255, 255, 255)
# the surf: a broken white line on the waterline, a fainter one under it
for x in range(SW):
    if (x * 7 + 3) % 11 < 8: d[x, y0] = (250, 252, 255, 255)
    if (x * 5 + 1) % 13 < 5: d[x, y0 + 1] = (215, 238, 252, 255)
pic.save("morsow-bg6.png")
# in the binoculars
mask = Image.new("L", (480, 270), 0); m = mask.load()
R, D = 118, 96
for cx in (240 - D, 240 + D):
    for yy in range(-R, R):
        hw = math.floor(math.sqrt(R * R - (yy + 0.5) ** 2))
        for xx in range(cx - hw, cx + hw): m[xx, 135 + yy] = 255
out = Image.new("RGB", (480, 270)); out.paste(pic.crop((60, 25, 540, 295)).convert("RGB"), (0, 0), mask)
out.resize((960, 540), Image.NEAREST).save("morsow-binoc6.png")
print("ok")
