"""The casino's tables in their place over the game's own picture of it without them (a preview): place.py <folder with empty.png, fwd.png, 151 to 166 m, the floor at row 150>."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; R = H.parents[2]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/people/roulette-raw")]
from build_atrium import washed                                                     # noqa: E402
import cut                                                                          # noqa: E402 (the roulette's two)
Y, X = np.mgrid[:96, :128]; FLOOR = 150; RX, BX = 281, 483   # (column 0 of the two pictures in the strip)
def keyed(name, wood):
    a = np.array(Image.open(H / f"tries/{name}.png").convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    v, n = np.unique(a[:30].reshape(-1, 3), axis=0, return_counts=True); near = np.abs(a - v[n.argmax()]).sum(-1) < (90 if wood else 75); ground = np.zeros_like(near)
    q = [(0, 0)]; ground[0, 0] = True                           # (the ground, from the corner in: the felt and the emerald leather are greens too)
    while q:
        y, x = q.pop()
        for c, d in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= c < 96 and 0 <= d < 128 and near[c, d] and not ground[c, d]: ground[c, d] = True; q.append((c, d))
    m = ~ground & (Y < 88)
    for _ in range(2):                                          # (its green on an edge)
        e = np.zeros_like(m); e[1:-1, 1:-1] = m[1:-1, 1:-1] & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
        m &= ~(e & (g > np.maximum(r, b) + 14) & ((Y != 55) if wood else (g > 135) & (g > 2.6 * r)))
    for _ in range(3):                                          # (a last pixel of the ground on an edge)
        e = np.zeros_like(m); e[1:-1, 1:-1] = m[1:-1, 1:-1] & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]); m &= ~(e & (np.abs(a - v[n.argmax()]).sum(-1) < 125) & (Y > 60))
    return a, m
def piece(name, wood, x0, x1): a, m = keyed(name, wood); return Image.fromarray(np.dstack((a, (m & (X >= x0) & (X < x1)) * 255)).astype(np.uint8), "RGBA")
def chair(look):
    a, m = keyed(f"roulette-{look}", look == "wood"); c = m & (X < 26) & ~((Y > 54) & (X > (22 if look == "wood" else 23)) & (Y < 61)); return Image.fromarray(np.dstack((a, c * 255)).astype(np.uint8), "RGBA").crop((6, 40, 28, 88))
def scene(base, look, people=True, k=0.2):
    b = base.convert("RGB").copy(); wood = look == "wood"; ch = washed(chair(look), k); fl = ch.transpose(Image.FLIP_LEFT_RIGHT)
    def lay(im, x, y): b.paste(im, (x, y), im)
    top = FLOOR - 88
    for x, im in ((RX + 6, ch), (RX + 104, fl), (BX + 15, ch), (BX + 91, fl)): lay(im, x, FLOOR - 48)
    lay(washed(piece(f"roulette-{look}", wood, 23, 111), k), RX, top)
    if people:
        from two import croupier, lady                          # (as drawn at the new table)
        for p in (croupier(), lady()): lay(washed(p, k), RX, top)
    lay(washed(piece(f"blackjack-{look}", wood, 32, 97), k), BX, top)
    if people: m = washed(Image.open(R / "assets/source/people/cowboy/back.png").convert("RGBA"), k); lay(m, 547 - 32, FLOOR - m.getbbox()[3])
    return b
if __name__ == "__main__":
    T = Path(sys.argv[1]); now, e = (Image.open(T / n).convert("RGB") for n in ("fwd.png", "empty.png")); L = [("7P  now", now), ("7S  honey wood and burgundy leather", scene(e, "wood")), ("7T  ivory and gold, emerald leather", scene(e, "ivory"))]
    F = ImageFont.truetype("arialbd.ttf", 20); o = Image.new("RGB", (1290, 3 * 290), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(L): d.text((8, i * 290 + 4), t, font=F, fill=(255, 214, 80)); o.paste(im.crop((180, 64, 610, 152)).resize((1290, 264), 0), (0, i * 290 + 28))
    o.save(T / "tables-place.png"); o = Image.new("RGB", (1500, 3 * 466), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(L): d.text((8, i * 466 + 4), t, font=F, fill=(255, 214, 80)); o.paste(im.crop((280, 80, 406, 152)).resize((756, 432), 0), (0, i * 466 + 30)); o.paste(im.crop((488, 80, 610, 152)).resize((732, 432), 0), (764, i * 466 + 30))
    o.save(T / "tables-close.png")
