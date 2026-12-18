"""Her own colours (her approved three pictures', and the shout's mouth), and a picture set on them: python colours.py -> cheer.png from tries/cheer-1.png"""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
PAL = {p[:3] for v in ("stand", "front", "back") for p in Image.open(H.parent / "champs_b" / f"{v}.png").convert("RGBA").get_flattened_data() if p[3] > 127}
MOUTH = {(200, 60, 80), (96, 24, 34)}
def green(p): return p[1] > p[0] + 34 and p[1] > p[2] + 34
def own(im, mouth=True):
    im = im.convert("RGBA"); o = Image.new("RGBA", im.size); near = {}; pal = PAL | (MOUTH if mouth else set())
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] < 128 or green(p): continue
            q = p[:3]
            if q not in near: near[q] = min(pal, key=lambda c: 2 * (c[0] - q[0]) ** 2 + 4 * (c[1] - q[1]) ** 2 + 3 * (c[2] - q[2]) ** 2)
            o.putpixel((x, y), (*near[q], 255))
    return o
if __name__ == "__main__":
    print(len(PAL), "colours"); own(Image.open(H / "tries/cheer-1.png")).save(H / "cheer.png")
