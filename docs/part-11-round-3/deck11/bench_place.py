"""The tries of the sauna's bench in its place, two as the old two stood, the massage's guest sat on the first as the game sets her: bench-place.png, bench-view.png"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent; SRC = ROOT / "assets/source/ship/sauna-bench-2"
WALL, VX, FY = (0xE9, 0xDF, 0xCC), 2654, 187
P = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))
NAMES = {1: "11DS", 2: "11DT", 3: "11DU"}


def key(p):
    im = Image.open(p).convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, _ = px[x, y]
            if g - r > 45 and g - b > 40: px[x, y] = (0, 0, 0, 0)
    return im


def wash(im, k=.2):
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                if r + g + b < 127 and max(r, g, b) < 58: r, g, b = 46, 34, 47
                px[x, y] = tuple(round(c * (1 - k) + w * k) for c, w in zip((r, g, b), WALL)) + (255,)
    return im


def cell(f):
    r, c = divmod(f, P["cols"]); sh = Image.open(ROOT / "assets/sprites" / P["sheets"][r // P["rows"]]).convert("RGBA"); r %= P["rows"]
    return sh.crop((c * 80, r * 80, c * 80 + 80, r * 80 + 80))


def scene(n, guest=True):
    im = Image.open(OUT / "bench-base.png").convert("RGBA"); b = wash(key(SRC / f"tries/{n}.png"))
    for x in (2858, 2913): im.alpha_composite(b, (x - VX - 48, FY - 56))
    if guest: im.alpha_composite(wash(cell(2665)), (2858 - VX - 40, FY - 80))
    return im.convert("RGB")


if __name__ == "__main__":
    f = ImageFont.truetype("arialbd.ttf", 22); o = Image.new("RGB", (1324, 964)); old = Image.open(OUT / "bench-sat.png")
    for k, (n, p) in enumerate([("now in the game", old)] + [(NAMES[n], scene(n)) for n in NAMES]):
        c = p.crop((160, FY - 70, 320, FY + 10)).resize((660, 330), 0).resize((660, 330)); c = p.crop((165, FY - 78, 330, FY + 12)).resize((660, 360), 0)
        ImageDraw.Draw(c).text((10, 8), n, font=f, fill="#fff2d8"); o.paste(c, (k % 2 * 664, k // 2 * 364))
    o.crop((0, 0, 1324, 724)).save(OUT / "bench-place.png"); scene(1).resize((960, 540), 0).save(OUT / "bench-view.png")
