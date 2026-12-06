"""The loose corner's moments, roughed on CJ (try2.png, the user's choice, 2026-12-06): the hanging corner taken out
(the stack's forward end closed by its own outline), then the corner drawn flat lifting (`rough-tell.png`) and whipped
straight out forward in a gust (`rough-gust.png`), 36 to 50 px over the floor at its tip (over her crawl, 33 px; into
her standing). Each to be redrawn by an edit of the whole picture, then the stack pasted back from try2.png.

    python assets/source/things/tarp/rough_states.py"""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
BG = (199, 202, 208)
OUTL, MID, DARK, LIGHT, ROPE = (39, 37, 25), (150, 145, 102), (118, 114, 78), (186, 180, 134), (122, 82, 50)


def bare():
    im = Image.open(HERE / "try2.png").convert("RGB")
    px = im.load()
    for y in range(36, 75):
        for x in range(80, 100):
            px[x, y] = BG
    d = ImageDraw.Draw(im)
    d.line([(99, 44), (99, 70)], fill=OUTL)               # the stack's forward end, its own outline
    for y in range(44, 70):
        if px[100, y] == BG:
            px[100, y] = MID
    return im


def flap(d, pts, fold):
    d.polygon(pts, fill=MID, outline=OUTL)
    d.line(fold, fill=DARK)


def main():
    tell = bare()
    d = ImageDraw.Draw(tell)
    flap(d, [(100, 42), (84, 34), (66, 30), (56, 34), (62, 40), (74, 44), (88, 50), (100, 54)], [(98, 46), (66, 34)])
    d.line([(57, 34), (52, 40)], fill=ROPE, width=2)
    tell.save(HERE / "rough-tell.png")
    gust = bare()
    d = ImageDraw.Draw(gust)
    flap(d, [(100, 40), (80, 32), (56, 28), (34, 30), (14, 28), (8, 32), (16, 36), (36, 38), (60, 40), (80, 44), (100, 52)],
         [(98, 46), (14, 32)])
    d.line([(40, 30), (60, 34), (82, 38)], fill=LIGHT)
    d.line([(9, 32), (3, 38)], fill=ROPE, width=2)
    gust.save(HERE / "rough-gust.png")
    W, H = gust.size
    sheet = Image.new("RGB", (W * 4, H * 8 + 8), (255, 255, 255))
    sheet.paste(tell.resize((W * 4, H * 4), Image.NEAREST), (0, 0))
    sheet.paste(gust.resize((W * 4, H * 4), Image.NEAREST), (0, H * 4 + 8))
    sheet.save(HERE / "rough-states-4x.png")


if __name__ == "__main__":
    main()
