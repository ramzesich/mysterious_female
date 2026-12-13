"""The steward's linen load (deck 9, finding 4, VJ): his trolley with its laundry sack off and three lots of linen drawn flat on
its top rail up to the corridor's ceiling, one lot for each door, for PixelLab to redraw in place. 60 x 132 px."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
HERE = Path(__file__).resolve().parent
RAIL = 26                       # the top rail's row in the trolley's picture
def bare():
    im = ImageOps.mirror(Image.open(HERE.parents[1] / "steward-trolley.png").convert("RGBA"))
    for y in range(RAIL):
        for x in range(im.width):
            q = im.getpixel((x, y))
            if x < 38 or (q[3] and min(q[:3]) > 140): im.putpixel((x, y), (0, 0, 0, 0))
    return im
OUT, W, G, B, P = (62, 53, 70, 255), (255, 255, 255, 255), (199, 220, 208, 255), (143, 211, 255, 255), (253, 203, 176, 255)
def box(d, x0, y0, x1, y1, c, lines=()):
    d.rectangle((x0, y0, x1, y1), fill=c, outline=OUT)
    for y in lines: d.line((x0 + 1, y, x1 - 1, y), fill=G if c == W else W)
def canvas():
    im = Image.new("RGBA", (60, 132), (0, 0, 0, 0)); im.alpha_composite(bare(), (8, 132 - 79)); return im, ImageDraw.Draw(im)
BASE = 132 - 79 + RAIL          # the load stands on this row
def folded():
    im, d = canvas()
    for k, (x0, x1) in enumerate(((16, 44), (18, 45), (17, 43))):
        b = BASE - 1 - 24 * k
        box(d, x0, b - 8, x1, b, W, (b - 3, b - 5)); box(d, x0 + 1, b - 16, x1 - 1, b - 8, B if k != 1 else P, (b - 11,)); box(d, x0 + 2, b - 23, x1 - 2, b - 16, W, (b - 19,))
    return im
def pillows():
    im, d = canvas()
    for k, (x0, x1) in enumerate(((15, 45), (16, 46), (15, 44))):
        b = BASE - 1 - 24 * k
        d.rounded_rectangle((x0, b - 12, x1, b), 5, fill=W, outline=OUT); d.rounded_rectangle((x0 + 1, b - 23, x1 - 1, b - 11), 5, fill=G, outline=OUT)
    return im
def bundles():
    im, d = canvas()
    for k, (x0, x1) in enumerate(((16, 45), (17, 44), (18, 45))):
        b = BASE - 1 - 24 * k
        d.rounded_rectangle((x0, b - 23, x1, b), 3, fill=W, outline=OUT); m = (x0 + x1) // 2
        d.rectangle((m - 1, b - 22, m + 1, b - 1), fill=(14, 175, 155, 255)); d.rectangle((x0 + 1, b - 13, x1 - 1, b - 11), fill=(14, 175, 155, 255))
    return im
if __name__ == "__main__":
    s = Image.new("RGB", (200, 132), (236, 226, 204))
    for i, (n, f) in enumerate((("folded", folded), ("pillows", pillows), ("bundles", bundles))):
        im = f(); im.save(HERE / f"rough-{n}.png"); s.paste(im, (i * 66, 0), im)
    s.resize((1200, 792), Image.NEAREST).save(HERE / "roughs.png")
