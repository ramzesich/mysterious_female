"""The second rough: the first redraw (tries/three-s3.png) at the game's size beside her (the diners a tenth smaller, the piece of sushi small), on clean green, to be redrawn crisp: rough2.png (192 x 128, room px = x + 96)."""
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import rough as rr, build_sushi as bs
H = Path(__file__).resolve().parent
def cut():
    a = np.array(Image.open(H / "tries/three-s3.png").convert("RGB")).astype(int); g = a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 14; pale = (a[..., 1] >= np.maximum(a[..., 0], a[..., 2])) & (a.min(-1) > 150); ok = g | pale
    seen = np.zeros_like(ok); q = deque([(y, x) for y in (0,) for x in range(192)] + [(y, x) for y in range(128) for x in (0, 191)])
    while q:
        y, x = q.popleft()
        if 0 <= y < 128 and 0 <= x < 192 and ok[y, x] and not seen[y, x]: seen[y, x] = True; q.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    m = ~(seen | g); p = Image.new("1", (192, 128)); ImageDraw.Draw(p).polygon([(90, 54), (104, 54), (105, 60), (106, 63), (105, 67), (103, 69), (108, 74), (110, 80), (110, 88), (80, 88), (78, 79), (74, 73), (74, 66), (86, 66), (87, 72), (90, 73), (89, 62)], fill=1); m |= np.array(p) & ~g
    return Image.fromarray(np.dstack((a, np.where(m, 255, 0))).astype(np.uint8))
def small(q, k): q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS); q.putalpha(q.getchannel("A").point(lambda v: 255 if v > 120 else 0)); return q
def rough():
    c = Image.new("RGBA", (192, 128), rr.GREEN); r = Image.fromarray(bs.room()).convert("RGBA"); im = cut(); d = ImageDraw.Draw(c)
    chef = im.crop((70, 50, 114, 88)); e = ImageDraw.Draw(chef); e.rectangle((5, 15, 16, 22), fill=(0, 0, 0, 0)); chef = small(chef, 0.9); c.alpha_composite(chef, (92 - chef.width // 2, 88 - chef.height))
    x, y = 79, 71; d.rectangle((x, y - 3, x + 5, y - 2), fill=(240, 130, 84, 255)); d.rectangle((x, y - 1, x + 5, y), fill=(250, 248, 240, 255)); d.rectangle((x - 2, y - 1, x - 1, y + 5), fill=(232, 168, 134, 255)); d.rectangle((x + 6, y - 1, x + 7, y + 5), fill=(232, 168, 134, 255)); d.rectangle((x - 1, y + 1, x + 8, y + 4), fill=(240, 182, 148, 255))
    for b in ((159, 88, 226, 98), (132, 98, 253, 128)): c.alpha_composite(r.crop(b), (b[0] - 96, b[1]))
    L = np.array(im.crop((0, 40, 42, 128))); L[40:, 33:] = 0; L = small(Image.fromarray(L), 0.93); c.alpha_composite(L, (3, 128 - L.height)); W = small(im.crop((155, 40, 192, 128)), 0.89); c.alpha_composite(W, (186 - W.width, 128 - W.height))
    P = im.crop((133, 70, 152, 98)); P = small(P, 0.9); c.alpha_composite(P, (136, 98 - P.height)); d.rectangle((40, 96, 56, 97), fill=(236, 238, 240, 255)); [d.rectangle((k, 93, k + 3, 95), fill=q) for k, q in ((43, (240, 130, 84, 255)), (48, (206, 72, 60, 255)))]
    return c
if __name__ == "__main__": im = rough(); im.save(H / "rough2.png"); im.resize((1152, 768), 0).save(H / "tries/rough2-big.png")
