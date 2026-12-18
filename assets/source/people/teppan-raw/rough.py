"""Teppanyaki's two grills with their people (deck 12; the user, 2026-12-18: "All the eaters must be regenerated and have proper animation loops"; the chefs the same two, made again): the roughs PixelLab redraws. The room's own counter (../../teppanyaki/tries/grill-s3.png)
on green, the people flat mannequins at their size beside her. Each 176 x 128, the grill's middle at x 88, the floor the foot (room px = x + 75, the right grill 240 on): rough-left.png, rough-right.png"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
H = Path(__file__).resolve().parent; R = H.parents[3]; GREEN = (0, 200, 60, 255); C0 = 88
SKIN, SKIND, K = (240, 184, 150), (214, 150, 118), (34, 30, 40)
pj = json.load(open(R / "assets/sprites/people.json")); C = pj["cell"]; sheets = [Image.open(R / f"assets/sprites/people-{i}.png").convert("RGBA") for i in range(len(pj["sheets"]))]
def person(n, face=1):
    s, k = divmod(pj["people"][n]["stand"], pj["cols"] * pj["rows"]); x, y = k % pj["cols"] * C, k // pj["cols"] * C; q = sheets[s].crop((x, y, x + C, y + C)); return q if face > 0 else ImageOps.mirror(q)
def base(chef, face):
    c = Image.new("RGBA", (176, 128), GREEN); q = person(chef, face); c.alpha_composite(q, (C0 - 40, 128 - 80 - 9));                                        # (9 px up, for their hands to show over the counter)
    g = Image.open(R / "assets/source/teppanyaki/tries/grill-s3.png").convert("RGBA"); d = ImageDraw.Draw(c)
    c.paste(g.crop((118, 93, 214, 99)), (C0 - 45, 93)); c.paste(g.crop((123, 99, 210, 122)), (C0 - 40, 99)); d.rectangle((C0 - 40, 122, C0 + 46, 127), fill=(30, 32, 42, 255)); return c
def chair(d, x, s):
    b = x - s * 10; d.rectangle((min(b, b + s * 2), 84, max(b, b + s * 2), 108), fill=(178, 48, 52)); d.rectangle((x - 10, 107, x + 9, 110), fill=(178, 48, 52)); d.rectangle((x - 10, 107, x + 9, 107), fill=(208, 84, 80)); [d.rectangle((k, 111, k + 1, 127), fill=K) for k in (x - 9, x + 7)]
def sitter(d, x, s, top, hair, shirt, legs, shoe, wide=12, arm=(0, 0)):
    """A grown-up on the chair, facing `s`: head 15 wide from row `top`, the seat at row 107."""
    X = lambda a, b: (min(x + s * a, x + s * b), max(x + s * a, x + s * b))
    def r(a, b, y0, y1, c): l, h = X(a, b); d.rectangle((l, y0, h, y1), fill=c)
    r(-wide // 2 - 1, wide // 2 - 1, top + 16, 107, shirt); r(-wide // 2, 11, 101, 107, legs); r(7, 12, 107, 122, legs); r(7, 15, 122, 125, shoe); r(-6, 7, top, top + 15, SKIN); r(-7, 3, top - 1, top + 5, hair); r(-7, -3, top, top + 10, hair); r(5, 5, top + 7, top + 8, K); r(8, 8, top + 8, top + 10, SKIN)
    (ax, ay) = arm; d.line((x + s * 1, top + 20, x + s * 8, 94, x + s * ax, ay), fill=shirt, width=5); d.rectangle((x + s * ax - 2, ay - 2, x + s * ax + 2, ay + 2), fill=SKIN)
def left():
    c = base("teppan_chef_a", 1); d = ImageDraw.Draw(c); chair(d, C0 - 56, 1); chair(d, C0 + 58, -1)
    sitter(d, C0 + 58, -1, 75, (112, 72, 46), (60, 110, 150), (70, 72, 90), (92, 60, 46), 13, (17, 91)); x = C0 + 58; [d.rectangle((x - 6, y, x + 6, y + 1), fill=(236, 230, 214)) for y in (93, 98, 103)]
    x = C0 - 56; d.rectangle((x - 7, 100, x + 5, 106), fill=(80, 110, 180)); d.rectangle((x - 12, 103, x - 5, 106), fill=(240, 236, 226)); d.rectangle((x - 5, 86, x + 5, 101), fill=(250, 206, 70)); d.ellipse((x - 7, 71, x + 8, 86), fill=SKIN); d.pieslice((x - 8, 69, x + 8, 85), 150, 330, fill=(190, 96, 50)); d.ellipse((x - 14, 70, x - 7, 82), fill=(190, 96, 50)); d.ellipse((x - 11, 66, x - 5, 74), fill=(190, 96, 50)); d.rectangle((x + 5, 78, x + 5, 79), fill=K)
    d.line((x + 1, 90, x + 11, 86, x + 15, 80), fill=(250, 206, 70), width=4); d.rectangle((x + 14, 77, x + 18, 81), fill=SKIN)
    for px, p in ((C0 - 37, 1), (C0 + 34, 1)): d.rectangle((px - 6, 92, px + 5, 93), fill=(236, 238, 240)); d.rectangle((px - 3, 89, px + 2, 91), fill=(196, 120, 64))
    d.line((C0 + 4, 82, C0 + 13, 87), fill=(236, 238, 240), width=4); d.rectangle((C0 + 12, 85, C0 + 16, 88), fill=SKIN); d.line((C0 + 16, 88, C0 + 23, 92), fill=(160, 168, 178), width=2)      # his knife over the plate
    return c
def right():
    c = base("teppan_chef_b", 1); d = ImageDraw.Draw(c); chair(d, C0 - 56, 1); chair(d, C0 + 58, -1)
    sitter(d, C0 - 56, 1, 72, (206, 160, 80), (84, 160, 120), (64, 78, 120), (230, 230, 226), 9, (15, 92)); sitter(d, C0 + 58, -1, 78, (96, 44, 40), (86, 116, 168), (60, 54, 62), (150, 60, 56), 16, (15, 92))
    for px in (C0 - 37, C0 + 34): d.rectangle((px - 6, 92, px + 5, 93), fill=(236, 238, 240))
    d.line((C0 + 4, 82, C0 + 13, 86), fill=K, width=4); d.rectangle((C0 + 12, 84, C0 + 16, 87), fill=SKIN); d.line((C0 + 17, 86, C0 + 26, 84), fill=(160, 168, 178), width=2); d.rectangle((C0 + 26, 82, C0 + 31, 84), fill=(206, 212, 218))   # her spatula
    for sx, sy in ((C0 - 22, 62), (C0 + 24, 60)): d.ellipse((sx - 2, sy - 2, sx + 2, sy + 1), fill=(246, 150, 110))
    return c
if __name__ == "__main__":
    L, Q = left(), right(); L.save(H / "rough-left.png"); Q.save(H / "rough-right.png"); o = Image.new("RGB", (1440, 512)); [o.paste(i.convert("RGB").resize((704, 512), 0), (k * 720, 0)) for k, i in enumerate((L, Q))]; o.save(H / "tries/roughs.png")
