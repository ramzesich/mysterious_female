"""The clips' first and last pictures: the trainer's (`set_up`, `set_down`, `set_one`) with the bar green and its plates magenta, so that the generated barbell can be found in
every frame and the one clean barbell drawn in its place; hers (64 x 96) with a green bar: `set_hang`, `set_hold` (her front view, the bar in her hands at her hips), `set_sit`
(sat on the floor, the dazed sit's own frame)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; R = H.parents[2]; T = H / "tries"; G, M = (0, 220, 60, 255), (255, 0, 255, 255)
def skin(p): return p[3] and p[0] > 110 and p[0] - p[2] > 30
def man(n, name):
    im = Image.open(T / f"{n}.png").convert("RGBA"); p = im.load(); ys = [y for y in range(im.height) if p[8, y][3]]; y0 = (min(ys) + max(ys)) // 2
    # the bar's light row: the row by the plates' middle where a run of columns between plate and fist is filled
    fill = [y for y in range(y0 - 5, y0 + 6) if all(p[x, y][3] for x in range(22, 28))]; y0 = fill[0]
    for x in range(im.width):
        for y in range(im.height):
            if p[x, y][3] and (x < 19 or x > 92 and x > 92): p[x, y] = M
    for x in range(19, 93):
        for y in range(y0, y0 + 3):
            if not skin(p[x, y]) and not (n == "down-s3" and False): p[x, y] = G
    im.save(T / f"set_{name}.png"); print(n, "bar's top row", y0, len(fill)); return im
def her():
    h = json.load(open(R / "assets/sprites/her.json", encoding="utf8"))["anims"]; s = Image.open(R / "assets/sprites/her.png").convert("RGBA"); n = s.width // 84
    def fr(k, i=0): f = h[k][i]; return s.crop((f % n * 84, f // n * 84, f % n * 84 + 84, f // n * 84 + 84))
    a = Image.open(T / "hang-s3.png").convert("RGBA"); p = a.load()
    for y in range(44, 66):
        for x in range(64):
            if p[x, y][3] and skin(p[x, y]): p[x, y] = (0, 0, 0, 0)
    for x in range(64):
        for y in range(10, 13):
            if not skin(p[x, y]): p[x, y] = G
    a.save(T / "set_hang.png")
    soles = 90; o = Image.new("RGBA", (64, 96)); g = fr("front").crop((10, 0, 74, 84)); o.alpha_composite(g, (1, soles - 83)); p = o.load(); hy = soles - 27
    for x in range(64):
        for y in range(hy, hy + 3):
            if not (p[x, y][3] and skin(p[x, y])): p[x, y] = G
    o.save(T / "set_hold.png")
    o = Image.new("RGBA", (64, 96)); g = fr("dazed-sit-plain", 1).crop((10, 0, 74, 84)); o.alpha_composite(g, (1, soles - 83)); o.save(T / "set_sit.png")
if __name__ == "__main__":
    man("tall-7", "up"); man("down-s3", "down"); man("one-s3", "one"); her()
