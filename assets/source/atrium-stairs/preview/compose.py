# The generated tries laid into the game's own picture of decks 5 and 6: the pier and the car behind, the steps, her, the balustrade.
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
REPO = r"C:\Users\ramze\Development\mysterious_female-refine"
cams = json.load(open("two.json"))
CX, Y5, Y6, RISE, RAIL = 4904, 1424, 1280, 8, 30
C, RIN, RMID, ROUT, TH, STEPS = 30, 46, 73, 100, 120, 16
OX, OY, W, H = 4664, 1116, 480, 414
LAND = Y5 - 2 * RISE
sx = lambda d, r, th: CX + d * (C + r * math.sin(math.radians(th)))
X = lambda x: int(round(x)) - OX
Y = lambda y: int(round(y)) - OY

def key(im):
    """Green out: a pixel is the ground where green leads red and blue by far; a fringe pixel loses its spill."""
    a = np.asarray(im.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lead = g - np.maximum(r, b)
    alpha = np.where(lead > 70, 0, 255).astype("uint8")
    spill = (lead > 12) & (alpha > 0)                              # a fringe pixel: its green taken down to its other colours
    a[..., 1] = np.where(spill, np.maximum(r, b) + 6, g)
    out = np.dstack([a.astype("uint8"), alpha])
    return Image.fromarray(out, "RGBA")

def steps_layer(name):
    im = Image.open(f"art/{name}.png").convert("RGB")
    # the base steps from the picture's own treads: one wide tread's band, laid twice
    k = 10
    th = TH * k / STEPS
    bx, by = int(round(sx(1, RIN, th))) - CX + 2, (LAND - RISE * (k + 1) - 4) - (Y5 - 192)
    band = im.crop((bx, by, bx + 44, by + 8))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 192 - 20, 46, 191], fill=(0, 255, 0))
    edge = band.getpixel((20, 5))
    im.paste(band.crop((0, 0, 41, 8)), (0, 192 - 12)); d.rectangle([0, 192 - 4, 40, 191], fill=edge)
    im.paste(band.crop((2, 0, 35, 8)), (0, 192 - 20))
    # (The user, 2026-12-11: past the tube's side the inner rail is behind the tubes, "should not be visible": what the
    # layer has over the pier's width above the quarter turn's rail top, world y 1279, is taken out.)
    # (Only what is behind the pier itself, to its edge at 79: cut to 81, two px of wall showed between the top tread and the
    # pier, the user: "Fill the circled gap. On both sides".)
    d.rectangle([0, 0, 79, 1279 - (Y5 - 192)], fill=(0, 255, 0))
    # (The user, 2026-12-11: on deck 6 "the green strip should be shorter (in height) at least two times": the top tread's
    # face over the walk's floor line, 4 px, is 2: its lit top row and one row of its carpet.)
    t = 1276 - (Y5 - 192)
    lit, body = im.crop((80, t, 144, t + 1)), im.crop((80, t + 3, 144, t + 4))
    d.rectangle([80, t, 143, t + 3], fill=(0, 255, 0))
    im.paste(lit, (80, t + 2)); im.paste(body, (80, t + 3))
    return key(im)

def car_layer():
    a = np.asarray(Image.open("art/car-33.png").convert("RGB")).astype(int).copy()
    h, w = a.shape[:2]
    lead = lambda: a[..., 1] - np.maximum(a[..., 0], a[..., 2])
    # the green left inside the cabin's outline (a notch at its lower left corner): each such pixel takes the one under it
    mended = 0
    for _ in range(3):
        L = lead()
        for y in range(h - 2, 0, -1):
            for x in range(1, w - 1):
                if L[y, x] > 12 and L[y + 1, x] <= 12 and L[y - 1, x] <= 12 and (L[y, x - 1] <= 12 or L[y, x + 1] <= 12):
                    a[y, x] = a[y + 1, x]; mended += 1
                elif 12 < L[y, x] <= 70 and L[y + 1, x] <= 12:
                    a[y, x] = a[y + 1, x]; mended += 1
    print("car pixels mended:", mended)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    alpha = np.full(r.shape, 255)
    alpha[(g - np.maximum(r, b)) > 70] = 0
    spill = ((g - np.maximum(r, b)) > 12) & (alpha > 0)
    a[..., 1] = np.where(spill, np.maximum(r, b) + 6, g)
    glass = (b > r + 25) & (b > 150) & (alpha > 0)                 # the pale blue glass: see-through
    glass[:, :7] = False; glass[:, 57:] = False                    # the corner posts stay solid: only the panes between them
    alpha[glass] = 120
    return Image.fromarray(np.dstack([a, alpha]).astype("uint8"), "RGBA")

def build(front_name, back_name, out, her_on=True):
    pier, glass, back, front, her = (Image.new("RGBA", (W, H)) for _ in range(5))
    mod = Image.open("art/pier-upper-32.png").convert("RGBA")
    for yb in (Y5, Y6):
        pier.alpha_composite(mod, (X(CX - 80), Y(yb - 144)))
    car = car_layer()
    pier.alpha_composite(car, (X(CX - 38) - 32, Y(Y6) - 88))
    dg = ImageDraw.Draw(glass)
    top = Y6 + 16
    for s in (-1, 1):                                               # the glass tubes on deck 5, by rule
        tx = CX + s * 38
        dg.rectangle([X(tx - 36), Y(top), X(tx + 36), Y(Y5 - 1)], fill=(160, 210, 240, 34))
        dg.rectangle([X(tx - 30), Y(top), X(tx - 28), Y(Y5 - 1)], fill=(255, 255, 255, 90))
        dg.rectangle([X(tx + 24), Y(top), X(tx + 24), Y(Y5 - 1)], fill=(255, 255, 255, 60))
        for ex in (tx - 36, tx + 36): dg.line([X(ex), Y(top), X(ex), Y(Y5 - 1)], fill=(214, 236, 246, 230))
        dg.rectangle([X(tx - 37), Y(Y5 - 5), X(tx + 37), Y(Y5 - 1)], fill=(170, 180, 190, 255)); dg.line([X(tx - 37), Y(Y5 - 5), X(tx + 37), Y(Y5 - 5)], fill=(230, 236, 240, 255))
        dg.rectangle([X(tx - 37), Y(top), X(tx + 37), Y(top + 3)], fill=(170, 180, 190, 255))
        dg.rectangle([X(tx - 36), Y(Y5 - 64), X(tx + 36), Y(Y5 - 63)], fill=(190, 200, 210, 255))
    b, f = steps_layer(back_name), key(Image.open(f"art/{front_name}.png"))
    for layer, im in ((back, b), (front, f)):
        layer.alpha_composite(im, (X(CX), Y(Y5 - 192)))
        layer.alpha_composite(im.transpose(Image.FLIP_LEFT_RIGHT), (X(CX - 144), Y(Y5 - 192)))
    if her_on:
        sheet = Image.open(REPO + r"\assets\sprites\her.png").convert("RGBA")
        meta = json.load(open(REPO + r"\assets\sprites\her.json")); c = meta["cell"]
        cell = lambda n: sheet.crop(((n % meta["cols"]) * c, (n // meta["cols"]) * c, (n % meta["cols"]) * c + c, (n // meta["cols"]) * c + c))
        k = 4; th = TH * (k - 0.5) / STEPS
        her.alpha_composite(cell(meta["anims"]["run"][2]), (X(sx(1, RMID, th)) - c // 2, Y(LAND - RISE * k) - c + 1))
        k = 12; th = TH * (k - 0.5) / STEPS
        her.alpha_composite(cell(meta["frames"]["back"]), (X(sx(-1, RMID, th)) - c // 2, Y(LAND - RISE * k) - c + 1))
    layers = (pier, glass, back, her, front)
    img = np.zeros((H, W, 3), "uint8")
    for tag, lo, hi in (("d6", OY, 1296), ("d5", 1296, OY + H)):
        cam = cams[tag]; oy = int(cam[1] + 0.5)
        plain, mag, grn = (np.asarray(Image.open(f"{tag}-{t}.png").convert("RGB")).astype(float) for t in ("plain", "mag", "grn"))
        inv = np.clip((mag[..., 0] - grn[..., 0] + grn[..., 1] - mag[..., 1] + mag[..., 2] - grn[..., 2]) / (255 * 3), 0, 1)[..., None]
        fg = mag - inv * np.array([255, 0, 255.0])
        behind = np.where(inv > 0.02, (plain - fg) / np.maximum(inv, 0.02), plain)
        base = Image.fromarray(np.clip(behind, 0, 255).astype("uint8")).convert("RGBA")
        for layer in layers: base.alpha_composite(layer.crop((0, oy - OY, W, oy - OY + 270)))
        res = np.clip(fg + inv * np.asarray(base.convert("RGB")).astype(float) + 0.5, 0, 255).astype("uint8")
        img[lo - OY:hi - OY] = res[lo - oy:hi - oy]
    im = Image.fromarray(img)
    im.save(f"art/{out}.png"); im.resize((W * 3, H * 3), Image.NEAREST).save(f"art/{out}-3x.png")
    return im

if __name__ == "__main__":
    im = build("front-t11", "back-t21", "placed8-A")
    im.crop((100, 20, 380, 320)).resize((840, 900), Image.NEAREST).save("art/placed8-A-crop-3x.png")
    old = Image.open("art/placed7-A.png")
    S = Image.new("RGB", (150 * 6 * 2 + 12, 50 * 6), (40, 40, 40))
    for i, p in enumerate((old, im)): S.paste(p.crop((240 + 60, 130, 240 + 210, 180)).resize((900, 300), Image.NEAREST), (i * 912, 0))
    S.save("art/placed8-strip-before-after-6x.png")
    print("ok")
