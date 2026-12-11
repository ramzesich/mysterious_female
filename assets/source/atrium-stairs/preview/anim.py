# Her four stair clips played over the approved picture as the game would place them: up the right arm, then down it.
# A step every 4 frames, her origin on the nosings' line, a frame of the clip by how far along a step she is.
import json, math
import numpy as np
from PIL import Image, ImageDraw
import compose_w as cw
from compose_w import CX, Y5, Y6, RISE, C, RMID, TH, STEPS, OX, OY, W, H, LAND, X, Y
cams = cw.cams
# the picture's own layers, once
pier, glass, back, front = (Image.new("RGBA", (W, H)) for _ in range(4))
mod = Image.open("art/pier-upper-32.png").convert("RGBA")
for yb in (Y5, Y6): pier.alpha_composite(mod, (X(CX - 80), Y(yb - 144)))
pier.alpha_composite(cw.car_layer(), (X(CX - 38) - 32, Y(Y6) - 88))
dg = ImageDraw.Draw(glass); top = Y6 + 16
for s in (-1, 1):
    tx = CX + s * 38
    dg.rectangle([X(tx - 36), Y(top), X(tx + 36), Y(Y5 - 1)], fill=(160, 210, 240, 34))
    dg.rectangle([X(tx - 30), Y(top), X(tx - 28), Y(Y5 - 1)], fill=(255, 255, 255, 90))
    dg.rectangle([X(tx + 24), Y(top), X(tx + 24), Y(Y5 - 1)], fill=(255, 255, 255, 60))
    for ex in (tx - 36, tx + 36): dg.line([X(ex), Y(top), X(ex), Y(Y5 - 1)], fill=(214, 236, 246, 230))
    dg.rectangle([X(tx - 37), Y(Y5 - 5), X(tx + 37), Y(Y5 - 1)], fill=(170, 180, 190, 255)); dg.line([X(tx - 37), Y(Y5 - 5), X(tx + 37), Y(Y5 - 5)], fill=(230, 236, 240, 255))
    dg.rectangle([X(tx - 37), Y(top), X(tx + 37), Y(top + 3)], fill=(170, 180, 190, 255))
    dg.rectangle([X(tx - 36), Y(Y5 - 64), X(tx + 36), Y(Y5 - 63)], fill=(190, 200, 210, 255))
b, f = cw.steps_layer("back-t21"), cw.key(Image.open("art/front-t11.png"))
for layer, im in ((back, b), (front, f)):
    layer.alpha_composite(im, (X(CX), Y(Y5 - 192))); layer.alpha_composite(im.transpose(Image.FLIP_LEFT_RIGHT), (X(CX - 144), Y(Y5 - 192)))
sides = []
for tag, lo, hi in (("d6", OY, 1296), ("d5", 1296, OY + H)):
    cam = cams[tag]; oy = int(cam[1] + 0.5)
    plain, mag, grn = (np.asarray(Image.open(f"{tag}-{t}.png").convert("RGB")).astype(float) for t in ("plain", "mag", "grn"))
    inv = np.clip((mag[..., 0] - grn[..., 0] + grn[..., 1] - mag[..., 1] + mag[..., 2] - grn[..., 2]) / (255 * 3), 0, 1)[..., None]
    fg = mag - inv * np.array([255, 0, 255.0])
    behind = np.where(inv > 0.02, (plain - fg) / np.maximum(inv, 0.02), plain)
    sides.append((oy, lo, hi, inv, fg, Image.fromarray(np.clip(behind, 0, 255).astype("uint8")).convert("RGBA")))
def render(her):
    img = np.zeros((H, W, 3), "uint8")
    for oy, lo, hi, inv, fg, base in sides:
        base = base.copy()
        for layer in (pier, glass, back, her, front): base.alpha_composite(layer.crop((0, oy - OY, W, oy - OY + 270)))
        res = np.clip(fg + inv * np.asarray(base.convert("RGB")).astype(float) + 0.5, 0, 255).astype("uint8")
        img[lo - OY:hi - OY] = res[lo - oy:hi - oy]
    return Image.fromarray(img)
clip = {n: [Image.open(f"clips/{n}/{i}.png").convert("RGBA") for i in range(8)] for n in ("stairs-up-b-east", "stairs-up-north", "stairs-down-east", "stairs-down-south")}
MID = {"stairs-up-b-east": 49, "stairs-up-north": 47, "stairs-down-east": 47, "stairs-down-south": 48}
FLOOR, TURN = 79, 8                       # the frames' floor row; the step where the arm turns away from us
def place(u, down):
    th = max(0.0, u) * TH / STEPS
    x = CX + 12 if u < 0 else cw.sx(1, RMID, th)
    y = Y5 - RISE * (u + 2) if u < 0 else LAND - RISE * u
    k = int(((-u if down else u) % 2) * 4 + 1e-6) % 8
    side = 0 <= u < TURN
    name = ("stairs-down-east" if side else "stairs-down-south") if down else ("stairs-up-b-east" if side else "stairs-up-north")
    im = clip[name][k]; mid = MID[name]
    if down and side: im = im.transpose(Image.FLIP_LEFT_RIGHT); mid = 95 - mid
    her = Image.new("RGBA", (W, H))
    her.alpha_composite(im, (X(x) - mid, Y(y) - FLOOR))
    return her
box = (X(CX - 70), Y(Y6 - 70), X(CX + 150), Y(Y5 + 8))
frames, picks = [], []
for down in (False, True):
    us = [(-2 + i / 4) for i in range(18 * 4 + 1)]
    if down: us = us[::-1]
    for i, u in enumerate(us):
        fr = render(place(u, down)).crop(box)
        frames.append(fr.resize((fr.width * 3, fr.height * 3), Image.NEAREST))
        if i % 9 == 4: picks.append(fr)
frames[0].save("clips/climb-in-place.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
for tag, sel in (("up", picks[:8]), ("down", picks[8:16])):
    S = Image.new("RGB", (sel[0].width * 4 * 2 + 18, sel[0].height * 2 * 2 + 6), (40, 40, 40))
    for i, p in enumerate(sel): S.paste(p.resize((p.width * 2, p.height * 2), Image.NEAREST), ((i % 4) * (p.width * 2 + 6), (i // 4) * (p.height * 2 + 6)))
    S.save(f"clips/climb-{tag}-strip.png")
print(len(frames), frames[0].size)
