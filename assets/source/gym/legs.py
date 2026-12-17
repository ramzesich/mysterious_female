"""The trainer with longer legs (the user: "his legs should be a tad longer"): rows of his own shorts, thighs and shins again (`up-s3`), the outline closed where the
redraw left it open, the bar a clean line. `tall(n)`: n of 3, 5 or 7 px; a 112 x 104 canvas, his soles on row 100."""
from pathlib import Path
from PIL import Image
T = Path(__file__).resolve().parent / "tries"; INK = (46, 34, 47, 255)
ROWS = {0: {}, 3: {72: 1, 77: 1, 81: 1}, 5: {72: 2, 77: 1, 81: 2}, 7: {72: 2, 77: 2, 81: 3}}
def base():
    im = Image.open(T / "up-s3.png").convert("RGBA"); p = im.load()
    for y in (75, 76, 77, 78): p[45, y] = INK                       # (his right leg's outer outline)
    for q in ((66, 73), (46, 73)): pass
    p[45, 79], p[45, 80] = INK, p[47, 80]; p[46, 79] = p[47, 79]
    L, R = 19, 92                                                   # the bar between the plates: a light line over a dark one
    ys = [y for y in range(8, 30) if sum(1 for x in range(60, 72) if p[x - 8, y][3]) > 8]; y0 = min(ys)
    for x in range(L, R + 1):
        skin = any(p[x, y][3] and p[x, y][0] > 150 and p[x, y][0] - p[x, y][2] > 40 for y in range(y0 - 3, y0 + 4))
        if not skin:
            for y in range(y0 - 2, y0 + 5): p[x, y] = (0, 0, 0, 0)
            p[x, y0], p[x, y0 + 1], p[x, y0 + 2] = (176, 178, 190, 255), (128, 128, 142, 255), INK
    return im, y0
def tall(n):
    im, _ = base(); rows = [y for y in range(im.height) for _ in range(1 + ROWS[n].get(y, 0))]; b = rows.index(92)
    o = Image.new("RGBA", (112, 104))
    for k, y in enumerate(rows):
        t = 100 + k - b
        if 0 <= t < 104: o.paste(im.crop((0, y, 112, y + 1)), (0, t))
    return o
if __name__ == "__main__":
    print(base()[1]); [tall(n).save(T / f"tall-{n}.png") for n in ROWS]
