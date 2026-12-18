"""The second roughs: the best of the first redraws (tries/left-*, right-*) at their size beside her, on clean green round the room's own counter, to be redrawn crisp: rough2-left.png, rough2-right.png (176 x 128, as rough.py's)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import rough as rr
H = Path(__file__).resolve().parent; C0 = rr.C0
def src(n):
    a = np.array(Image.open(H / f"tries/{n}.png").convert("RGB")).astype(int); g = (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 60) | ((a.min(-1) > 110) & (np.arange(128)[:, None] > 120) if n == "left-s11" else False)
    if n == "right-s3":                                                                # (his green hoodie plum: no green on a green ground)
        m = ~g & (a[..., 1] > a[..., 0] + 8) & (a[..., 1] > a[..., 2] + 4); l = a[m].max(-1) / 160; a[m] = (np.array((150, 104, 168))[None] * l[:, None]).clip(0, 255)
    return Image.fromarray(np.dstack((a, np.where(g, 0, 255))).astype(np.uint8))
def cut(n, box, drop=()):
    q = src(n).crop(box); d = ImageDraw.Draw(q); [d.rectangle((b[0] - box[0], b[1] - box[1], b[2] - box[0], b[3] - box[1]), fill=(0, 0, 0, 0)) for b in drop]; return q.crop(q.getbbox())
def small(q, k):
    if k == 1: return q
    q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS); q.putalpha(q.getchannel("A").point(lambda v: 255 if v > 120 else 0)); return q
def base():
    c = Image.new("RGBA", (176, 128), rr.GREEN); g = Image.open(rr.R / "assets/source/teppanyaki/tries/grill-s3.png").convert("RGBA"); top, front = g.crop((118, 93, 214, 99)), g.crop((123, 99, 210, 122)); return c, lambda: (c.paste(top, (C0 - 45, 93)), c.paste(front, (C0 - 40, 99)), ImageDraw.Draw(c).rectangle((C0 - 40, 122, C0 + 46, 127), fill=(30, 32, 42, 255)))
P = dict(girl=("left-s11", (12, 50, 50, 124), ((42, 76, 50, 124),)), dad=("left-s11", (122, 50, 162, 122), ((122, 50, 125, 124), (122, 86, 132, 91), (122, 91, 132, 115))), chefm=("left-s11", (74, 44, 112, 85), ()),
         lanky=("right-s3", (16, 60, 52, 128), ((46, 84, 52, 119), (43, 91, 52, 119))), chefw=("right-s3", (70, 54, 122, 92), ((108, 54, 122, 66),)), strong=("right-s11", (126, 56, 162, 128), ((126, 88, 134, 91), (126, 91, 132, 116))))
def build(k=0.9, kc=0.95):
    out = []
    for chef, l, r in (("chefm", "girl", "dad"), ("chefw", "lanky", "strong")):
        c, counter = base(); q = small(cut(*P[chef]), kc); c.alpha_composite(q, (C0 - q.width // 2 + (4 if chef == "chefm" else 2), 94 - q.height)); counter()
        a, b = small(cut(*P[l]), k), small(cut(*P[r]), k); c.alpha_composite(a, (C0 - 44 + 1 - a.width, 128 - a.height)); c.alpha_composite(b, (C0 + 42, 128 - b.height)); d = ImageDraw.Draw(c)
        for x in (C0 - 37, C0 + 34):
            d.rectangle((x - 6, 93, x + 5, 93), fill=(236, 238, 240)); d.rectangle((x - 5, 94, x + 4, 94), fill=(190, 196, 204))
            if chef == "chefm": d.rectangle((x - 3, 90, x + 2, 92), fill=(224, 170, 92)); d.rectangle((x - 1, 89, x + 1, 89), fill=(240, 200, 130))
        if chef == "chefw":                                                             # (scraps of the generated counter and floor; his hand, lost with them)
            d.rectangle((39, 118, 47, 127), fill=rr.GREEN); t = np.array(c); m = (np.arange(128)[:, None] > 123) & (np.arange(176)[None] > 128) & (t[..., :3].min(-1) > 90); t[m] = rr.GREEN; c = Image.fromarray(t); d = ImageDraw.Draw(c)
            d.rectangle((34, 90, 39, 94), fill=(150, 104, 168)); d.rectangle((40, 90, 44, 94), fill=rr.SKIN)
        else: d.rectangle((36, 92, 39, 102), fill=rr.GREEN)
        out.append(c)
    return out
if __name__ == "__main__":
    o = Image.new("RGB", (1600, 1090), "white"); her = Image.open(rr.R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    for j, k in enumerate((1, 0.9)):
        for i, c in enumerate(build(k)):
            w = Image.new("RGBA", (200, 128), (72, 76, 92, 255)); t = np.array(c); t[np.abs(t[..., :3].astype(int) - np.array(rr.GREEN[:3])).sum(-1) < 12] = 0; w.alpha_composite(Image.fromarray(t)); w.alpha_composite(her, (177 - 42, 45)); o.paste(w.convert("RGB").crop((0, 40, 200, 128)).resize((790, 348), 0), (i * 800, j * 360))
    o.crop((0, 0, 1600, 710)).save(H / "tries/rough2-big.png")
    for n, c in zip(("left", "right"), build()): c.save(H / f"rough2-{n}.png")
