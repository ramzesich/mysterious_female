"""The three poses set on the flight's own steps (canvas 96 x 96, its top left at 5542, 440 in the world). step-*.png"""
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent
OX, OY = 5542, 440
def steps(ox=OX, oy=OY, w=96, h=96):
    im = Image.new("RGBA", (w, h)); px = im.load()
    for i in range(18):
        ax, ay = round(5616 - 176 * i / 18), round(560 - 144 * i / 18); bx, by = round(5616 - 176 * (i + 1) / 18), round(560 - 144 * (i + 1) / 18)
        for y in range(by, ay + THICK):
            for x in range(bx, ax):
                c = CARPET if y < by + 3 else SIDE
                if x == bx and y < by + 4: c = NOSE
                if 0 <= x - ox < w and 0 <= y - oy < h: px[x - ox, y - oy] = c + (255,)
    return im
THICK = 8; CARPET, SIDE, NOSE = (0x0b, 0x5e, 0x65), (0xd8, 0xcd, 0xb8), (0x2e, 0x22, 0x2f)
if __name__ == "__main__":
    from PIL import ImageDraw
    pan = Image.open(R / "panel-rough.png")
    for k, dx in (("pleased", -5), ("hold", -3), ("catch", -5)):
        s = steps(); src = Image.open(R / f"{k}.png").convert("RGBA")
        if k == "catch": ImageDraw.Draw(src).rectangle((8, 0, 40, 41 - 30 + 13), fill=(0, 0, 0, 0))
        man, p = src.copy(), src.copy()
        if k != "catch":
            for y in range(96):
                for x in range(96):
                    r, g, b, a = man.getpixel((x, y))
                    skin = r > 190 and g > 120 and 40 <= y <= 60 and x < 47
                    if x >= 42 and 28 <= y < 76 and not skin: man.putpixel((x, y), (0, 0, 0, 0))
            s.alpha_composite(pan, (5584 - OX, 458 - OY))
            m2 = Image.new("RGBA", (96, 96)); m2.paste(man, (dx, 430 - OY)); s.alpha_composite(m2)
        else:
            m2 = Image.new("RGBA", (96, 96)); m2.paste(src, (0, 430 - OY)); s.alpha_composite(m2)
        s.save(R / f"step-{k}-rough.png")
