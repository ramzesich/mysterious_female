"""The stills in La Cucina, over the game's own picture of it (a preview): now, and with the two made again, each at their own table, washed as the room."""
import os, sys
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont
from cut import frame
from rough import piece, A
T = os.environ["LOCALAPPDATA"].replace("\\", "/") + "/Temp/bumbusik-npc/bgnpc/"
full, w20 = (np.array(piece("cucina-table" + s)).astype(float) for s in ("", "-w20")); on = full[..., 3] > 0
W = ((w20 - 0.8 * full) / 0.2)[on][:, :3]; WASH = np.median(W, 0); print("wash toward", WASH)
def washed(im, k):
    a = np.array(im).astype(float); a[..., :3] = a[..., :3] * (1 - k) + WASH * k; return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), "RGBA")
now = Image.open(T + "cucina.png").convert("RGB")
def scene(k, pics):
    b = now.copy()
    for who, mid in (("lady", 187), ("man", 394)):
        s = -1 if who == "lady" else 1; x0 = mid - 33 if s < 0 else mid + 2; box = (x0, 129, x0 + 31, 176); src = (2 * mid - box[2], 129, 2 * mid - box[0], 176)
        b.paste(ImageOps.mirror(now.crop(src)), box[:2])
        p = washed(frame(pics, who), k); b.paste(p, (mid - 64, 176 - 88), p)
    return b
if __name__ == "__main__":
    F = ImageFont.truetype("arialbd.ttf", 22); L = [("5ZJ  now", now), ("5ZK  made again, in the room's own colours", scene(0.0, "tries/pair-s3.png"))]
    o = Image.new("RGB", (960, 2 * 330), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(L): o.paste(im.crop((0, 55, 480, 200)).resize((960, 290), 0), (0, i * 330 + 34)); d.text((8, i * 330 + 5), t, font=F, fill=(255, 214, 80))
    o.save(T + "cucina-1.png")
    z = Image.new("RGB", (4 * 400 + 30, 400 + 34), (14, 14, 20)); d = ImageDraw.Draw(z)
    for i, (t, im, x) in enumerate(((L[0][0], now, 187), (L[1][0][:3], L[1][1], 187), (L[0][0], now, 394), (L[1][0][:3], L[1][1], 394))):
        z.paste(im.crop((x - 40, 102, x + 40, 182)).resize((400, 400), 0), (i * 410, 34)); d.text((i * 410 + 6, 5), t, font=F, fill=(255, 214, 80))
    z.save(T + "cucina-1-close.png")
