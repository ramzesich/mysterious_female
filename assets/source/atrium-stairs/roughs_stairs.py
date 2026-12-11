# The right half of the staircase as two flat roughs on green, at the game's size: what is behind her (the treads, the
# base steps, the inner rail) and what is in front of her (the outer cream band, the brass balustrade, the handrail, the newel).
# The left half is the mirror. World x from CX, y from TOP: canvas 144 x 192, the floor line its bottom edge.
import math
from PIL import Image, ImageDraw
CX, Y5, Y6, RISE, RAIL = 4904, 1424, 1280, 8, 30
C, RIN, RMID, ROUT, TH, STEPS = 30, 46, 73, 100, 120, 16
W, H = 144, 192
TOP = Y5 - H
GREEN = (0, 255, 0)
CREAM, CREAM_HI, CREAM_SH, CREAM_FAR = (244, 239, 228), (255, 250, 240), (217, 207, 184), (226, 219, 203)
TEAL, TEAL_HI, TEAL_DK, SHADE = (11, 94, 101), (14, 175, 155), (8, 62, 72), (46, 34, 47)
GOLD, GOLD_HI, GOLD_DK = (217, 164, 59), (251, 224, 138), (158, 110, 36)
WOOD, WOOD_HI, WOOD_DK = (158, 69, 57), (205, 104, 61), (110, 39, 39)
FAR_GOLD, FAR_WOOD = (201, 172, 110), (150, 96, 80)
LAND = Y5 - 2 * RISE
X = lambda x: int(round(x)) - CX
Y = lambda y: int(round(y)) - TOP
hgt = lambda th: LAND - (LAND - Y6) * th / TH
sx = lambda r, th: CX + C + r * math.sin(math.radians(th))
N = 700

def back():
    im = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(im)
    # the base steps from the front, the landing
    for k, half in ((1, C + 10), (2, C + 2)):
        y = Y5 - RISE * k
        d.rectangle([X(CX), Y(y + 2), X(CX + half), Y(y + RISE - 1)], fill=CREAM)
        d.line([X(CX), Y(y + RISE - 1), X(CX + half), Y(y + RISE - 1)], fill=CREAM_SH)
        d.rectangle([X(CX), Y(y - 4), X(CX + half), Y(y - 1)], fill=TEAL)
        d.line([X(CX), Y(y - 4), X(CX + half), Y(y - 4)], fill=TEAL_HI)
        for fx in range(CX + 2, CX + half - 1, 5): d.point((X(fx), Y(y - 2 - (fx % 2))), fill=TEAL_HI)
        d.rectangle([X(CX), Y(y), X(CX + half), Y(y + 1)], fill=TEAL_DK)
    # the inner rail: across the landing, then up the arm's inner side
    iy = LAND - 4
    d.rectangle([X(CX), Y(iy - RAIL), X(CX + C), Y(iy - RAIL + 2)], fill=FAR_WOOD)
    d.line([X(CX), Y(iy - 3), X(CX + C), Y(iy - 3)], fill=FAR_GOLD)
    for x in (CX, CX + 20): d.line([X(x), Y(iy - RAIL + 3), X(x), Y(iy - 3)], fill=FAR_GOLD)
    d.ellipse([X(CX + 10) - 7, Y(iy - RAIL // 2) - 7, X(CX + 10) + 7, Y(iy - RAIL // 2) + 7], outline=FAR_GOLD)
    for i in range(N + 1):
        th = TH * i / N
        x, y = sx(RIN, th), hgt(th) - 4
        d.rectangle([X(x) - 1, Y(y - RAIL), X(x), Y(y - RAIL + 2)], fill=FAR_WOOD)
        d.point((X(x), Y(y - 3)), fill=FAR_GOLD)
        d.rectangle([X(x) - 1, Y(y + 1), X(x), Y(y + 9)], fill=CREAM_FAR)
    for k in range(0, STEPS + 1, 2):
        th = TH * k / STEPS
        x, y = sx(RIN, th), hgt(th) - 4
        d.line([X(x), Y(y - RAIL + 3), X(x), Y(y - 3)], fill=FAR_GOLD)
    for k in range(STEPS - 1, -1, -1):                       # the treads, the far ones first
        t0, t1 = TH * k / STEPS, TH * (k + 1) / STEPS
        xs = [sx(r, t) for r in (RIN, ROUT) for t in (t0, t1)]
        x0, x1 = min(xs), max(xs)
        y = LAND - RISE * (k + 1)
        d.rectangle([X(x0), Y(y - 4), X(x1), Y(y - 1)], fill=TEAL)
        d.line([X(x0), Y(y - 4), X(x1), Y(y - 4)], fill=TEAL_HI)
        for fx in range(int(x0) + 2, int(x1) - 1, 5): d.point((X(fx), Y(y - 2 - (fx % 2))), fill=TEAL_HI)
        d.rectangle([X(x0), Y(y), X(x1), Y(y + 1)], fill=TEAL_DK)
        d.rectangle([X(x0), Y(y + 2), X(x1), Y(y + 3)], fill=SHADE)
    return im

def front():
    im = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(im)
    for i in range(N + 1):
        th = TH * i / N
        x, y = sx(ROUT, th), hgt(th)
        d.rectangle([X(x) - 1, Y(y + 1), X(x) + 1, Y(y + 13)], fill=CREAM)
    for i in range(N + 1):
        th = TH * i / N
        x, y = sx(ROUT, th), hgt(th)
        d.rectangle([X(x) - 1, Y(y + 1), X(x) + 1, Y(y + 1)], fill=CREAM_HI)
        d.rectangle([X(x) - 1, Y(y + 11), X(x) + 1, Y(y + 12)], fill=CREAM_SH)
        d.rectangle([X(x) - 1, Y(y + 13), X(x) + 1, Y(y + 13)], fill=GOLD)
        d.rectangle([X(x) - 1, Y(y - 2), X(x) + 1, Y(y - 1)], fill=GOLD)
    posts = [TH * k / STEPS for k in range(0, STEPS + 1, 2)]
    for p, q in zip(posts, posts[1:]):                       # a panel between posts: nested rings round a disc
        xa, xb = sx(ROUT, p), sx(ROUT, q)
        mx, my = (xa + xb) / 2, hgt((p + q) / 2) - RAIL // 2 - 1
        rx = min(9, abs(xb - xa) * 0.42)
        if rx < 1.5: continue
        d.ellipse([X(mx - rx), Y(my) - 9, X(mx + rx), Y(my) + 9], outline=GOLD)
        d.ellipse([X(mx - rx * 0.6), Y(my) - 4, X(mx + rx * 0.6), Y(my) + 7], outline=GOLD_HI)
        if rx > 4: d.ellipse([X(mx) - 2, Y(my) + 1, X(mx) + 2, Y(my) + 5], fill=GOLD, outline=GOLD_DK)
    for th in posts[1:]:
        x, y = sx(ROUT, th), hgt(th)
        d.line([X(x), Y(y - RAIL + 3), X(x), Y(y - 3)], fill=GOLD_HI)
        d.line([X(x) + 1, Y(y - RAIL + 3), X(x) + 1, Y(y - 3)], fill=GOLD_DK)
    for i in range(N + 1):
        th = TH * i / N
        x, y = sx(ROUT, th), hgt(th) - RAIL
        d.rectangle([X(x) - 1, Y(y - 1), X(x) + 1, Y(y + 2)], fill=WOOD)
    for i in range(N + 1):
        th = TH * i / N
        x, y = sx(ROUT, th), hgt(th) - RAIL
        d.point((X(x), Y(y - 1)), fill=WOOD_HI); d.point((X(x), Y(y + 2)), fill=WOOD_DK)
    # the newel on the floor at the entry's side: a brass post on a cream stepped base, the rail curled over it
    nx = CX + C + 5
    d.rectangle([X(nx) - 3, Y(LAND - RAIL + 4), X(nx) + 3, Y(Y5 - 1)], fill=GOLD)
    d.line([X(nx) - 2, Y(LAND - RAIL + 4), X(nx) - 2, Y(Y5 - 1)], fill=GOLD_HI)
    d.line([X(nx) + 3, Y(LAND - RAIL + 4), X(nx) + 3, Y(Y5 - 1)], fill=GOLD_DK)
    d.rectangle([X(nx) - 5, Y(Y5 - 6), X(nx) + 5, Y(Y5 - 4)], fill=CREAM)
    d.rectangle([X(nx) - 7, Y(Y5 - 3), X(nx) + 7, Y(Y5 - 1)], fill=CREAM_SH)
    vx, vy = nx, LAND - RAIL + 1
    d.ellipse([X(vx) - 7, Y(vy) - 5, X(vx) + 6, Y(vy) + 5], fill=WOOD, outline=WOOD_DK)
    d.arc([X(vx) - 4, Y(vy) - 3, X(vx) + 4, Y(vy) + 3], 0, 300, fill=WOOD_HI)
    return im

if __name__ == "__main__":
    b, f = back(), front()
    b.save("art/rough-back2.png"); f.save("art/rough-front2.png")
    sheet = Image.new("RGB", (W * 4 * 2 + 12, H * 4), (40, 40, 40))
    sheet.paste(b.resize((W * 4, H * 4), Image.NEAREST), (0, 0)); sheet.paste(f.resize((W * 4, H * 4), Image.NEAREST), (W * 4 + 12, 0))
    sheet.save("art/rough-layers2-4x.png")
    print("ok")
