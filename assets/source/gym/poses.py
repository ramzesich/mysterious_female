"""The roughs of the barbell's poses, for edit_image_pro_flash: `in_down` (the bar on the floor, he bent to it), `in_one` (the bar in one hand, the other held out), both from
`tall-7` (112 x 104, soles on row 100); `in_hang` (she facing us, hanging by both hands from a piece of the bar; 64 x 96, the bar's top row 10)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; R = H.parents[2]; T = H / "tries"
INK, SK, SD = (46, 34, 47, 255), (230, 160, 116, 255), (196, 116, 80, 255); BAR = 17
up = Image.open(T / "tall-7.png").convert("RGBA")
def barbell():
    """The bar with its plates alone, its light line on row BAR."""
    o = Image.new("RGBA", up.size); o.paste(up.crop((0, 0, 19, 40)), (0, 0)); o.paste(up.crop((93, 0, 112, 40)), (93, 0)); d = ImageDraw.Draw(o)
    for k, c in enumerate(((176, 178, 190, 255), (128, 128, 142, 255), INK)): d.line((19, BAR + k, 92, BAR + k), fill=c)
    return o
def limb(d, pts, w=6):
    for a, b in zip(pts, pts[1:]): d.line((*a, *b), fill=INK, width=w + 2)
    for a, b in zip(pts, pts[1:]): d.line((*a, *b), fill=SK, width=w)
    for x, y in pts[1:-1]: d.ellipse((x - w // 2, y - w // 2, x + w // 2, y + w // 2), fill=SK)
def trunk():
    o = Image.new("RGBA", up.size); o.paste(up.crop((47, 33, 66, 82)), (47, 33)); return o
def legs(): o = Image.new("RGBA", up.size); o.paste(up.crop((36, 70, 76, 104)), (36, 70)); return o
def down():
    o = Image.new("RGBA", up.size); d = ImageDraw.Draw(o); drop = 25
    feet = up.crop((36, 90, 76, 104)); o.paste(feet, (36, 90), feet)
    for s in (-1, 1): limb(d, [(56 + s * 6, 84), (56 + s * 15, 82), (56 + s * 11, 93)], 7); d.line((56 + s * 4, 83, 56 + s * 12, 81), fill=(98, 98, 120, 255), width=8)
    t = trunk().crop((0, 33, 112, 70)); o.paste(t, (0, 33 + drop), t); b = barbell(); o.alpha_composite(b.crop((0, 0, 112, 40)), (0, 89 - BAR - 1))
    for s in (-1, 1): limb(d, [(56 + s * 11, 73), (56 + s * 19, 79), (56 + s * 20, 88)], 6); d.rectangle((56 + s * 20 - 3, 86, 56 + s * 20 + 3, 91), fill=SD, outline=INK)
    return o
def one():
    o = Image.new("RGBA", up.size); l = legs(); o.alpha_composite(l); o.alpha_composite(trunk()); d = ImageDraw.Draw(o); o.alpha_composite(barbell())
    limb(d, [(46, 50), (42, 38), (52, 19)], 7); d.rectangle((49, 14, 56, 21), fill=SD, outline=INK)
    limb(d, [(67, 50), (74, 61), (82, 59)], 6); d.rectangle((81, 57, 87, 60), fill=SD, outline=INK); return o
def hang():
    h = json.load(open(R / "assets/sprites/her.json", encoding="utf8"))["anims"]; s = Image.open(R / "assets/sprites/her.png").convert("RGBA"); n = s.width // 84; f = h["front"][0]
    g = s.crop((f % n * 84, f // n * 84, f % n * 84 + 84, f // n * 84 + 84)); o = Image.new("RGBA", (64, 96)); o.alpha_composite(g.crop((10, 0, 74, 84)), (1, -3)); d = ImageDraw.Draw(o); b = g.getbbox(); t0 = b[1] - 3; [o.putpixel((x, y), (0, 0, 0, 0)) for y in range(t0 + 23, t0 + 42) for x in range(64) if abs(x - 32) > 7]; print("her front", b)
    for k, c in enumerate(((176, 178, 190, 255), (128, 128, 142, 255), INK)): d.line((0, 10 + k, 63, 10 + k), fill=c)
    top = b[1] - 3
    for q in (-1, 1): limb(d, [(32 + q * 9, top + 20), (32 + q * 12, top + 8), (32 + q * 11, 12)], 4); d.rectangle((32 + q * 11 - 2, 9, 32 + q * 11 + 2, 14), fill=(244, 180, 150, 255), outline=INK)
    return o
if __name__ == "__main__":
    L = [("in_down", down()), ("in_one", one()), ("in_hang", hang())]; s = Image.new("RGB", (112 * 5 * 3 - 200, 104 * 5), (176, 196, 205))
    for k, (n, im) in enumerate(L): im.save(T / f"{n}.png"); g = im.resize((im.width * 5, im.height * 5), 0); s.paste(g, (k * 560, 0), g)
    s.save(T / "look.png")
