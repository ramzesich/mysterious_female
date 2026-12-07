"""Deck 7's play-test, 7: the VR girl's two looks in her place beside Bumbusik. Into pt7-girl.png (4x).

    python docs/part-11-round-3/deck7/pt7_girl.py"""
import sys
import pt7_rough as r
from pt7_rough import BASE, FLOOR, HERE, HER, ROOT, X, her
from PIL import Image
sys.path.insert(0, str(ROOT / "tools"))
import build_people as bp
T = ROOT / "assets/source/people/vrgirl-raw/tries"
o = Image.new("RGB", (2 * 840 + 10, 560), "white")
for i, (n, k) in enumerate((("girl-b", 0.68), ("girl-c", 1))):
    im = Image.open(T / f"{n}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    if k != 1:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.BOX)
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                p = px[x, y]
                px[x, y] = p[:3] + (255,) if p[3] > 127 else (0, 0, 0, 0)
    print(n, im.size)
    f = BASE.copy()
    f.alpha_composite(im, (round(X(192.4)), FLOOR + 1 - im.height))
    her(f, HER, "stand", 0, X(191.75))
    x = round(X(192.1))
    c = f.convert("RGB").crop((x - 70, FLOOR - 88, x + 70, FLOOR + 5))
    o.paste(c.resize((840, 558), 0), (850 * i, 0))
o.save(HERE / "pt7-girl.png")
