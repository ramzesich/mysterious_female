"""The gym's roughs (11EQ, after the user's photo of the real one), at the game's size, for edit_image_pro_flash. The room is 960 x 128 (82 to 102 m, ceiling to floor).
`in_bay` its forward 256 px (the panelled end with the clock, a column, a window, a column, the next window), `in_mirror` its aft 224 px (the last column, the panelling, the
mirrors), `in_stack` the silver weight machine, `in_up` the trainer facing us, the barbell over his head (112 x 96, his soles on row 92)."""
import json, random
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; R = H.parents[2]; T = H / "tries"; HT = 128
WOOD, DARK, LITE = (150, 84, 50), (112, 58, 38), (184, 112, 68); MAH, MAHD, MAHL = (110, 56, 48), (84, 40, 38), (134, 74, 58); BRASS = (214, 176, 96); GLASS = (140, 202, 240); WHITE = (246, 244, 238)
COLS = [56 + k * 138 for k in range(6)]
def column(d, x):
    for k, c in enumerate([DARK, DARK, WOOD, WOOD, LITE, LITE, (200, 130, 82), LITE, LITE, WOOD, WOOD, WOOD, DARK, DARK, (84, 42, 32)]): d.line((x - 7 + k, 10, x - 7 + k, HT), fill=c)
    for k in range(17): d.line((x - 8 + k, 0, x - 8 + k, 10), fill=(250, 248, 242) if 3 < k < 10 else (224, 222, 218) if k < 14 else (190, 188, 188))
    d.line((x - 8, 11, x + 8, 11), fill=(120, 100, 96))
def panels(d, a, b): d.rectangle((a, 0, b, HT), fill=MAH); [d.line((x, 0, x, HT), fill=MAHD) for x in range(a, b, 12)]; [d.line((x + 1, 0, x + 1, HT), fill=MAHL) for x in range(a, b, 12)]
def room():
    im = Image.new("RGB", (960, HT), (232, 224, 210)); d = ImageDraw.Draw(im); panels(d, 0, 48); panels(d, 754, 960)
    for x in COLS[:-1]:
        a, b = x + 8, x + 130; d.rectangle((a, 8, b - 1, 118), fill=WHITE); d.rectangle((a + 4, 12, b - 5, 113), fill=GLASS); d.rectangle((a + 59, 12, a + 62, 113), fill=WHITE); d.rectangle((a, 119, b, HT), fill=MAH); d.line((a, 119, b, 119), fill=MAHL)
    for x in COLS: column(d, x)
    a, b = 772, 942; d.rectangle((a - 2, 12, b + 2, 118), fill=BRASS); d.rectangle((a, 14, b, 116), fill=(176, 200, 208))
    for q in (a + 8, a + 62, a + 118): d.line((q, 115, q + 34, 15), fill=(216, 232, 236), width=4)
    for q in (a + 57, a + 114): d.line((q, 14, q, 116), fill=(140, 160, 168))
    x, y = 27, 28; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(46, 34, 47)); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(250, 246, 236)); d.line((x, y, x, y - 5), fill=(46, 34, 47)); d.line((x, y, x + 4, y + 2), fill=(46, 34, 47))
    return im
def stack():
    m = Image.new("RGBA", (64, 64)); d = ImageDraw.Draw(m); K = (46, 40, 50); o = 6
    d.rounded_rectangle((o, 2, o + 21, 60), 5, fill=K); d.rounded_rectangle((o + 3, 5, o + 18, 57), 3, fill=(168, 172, 178)); d.rectangle((o + 4, 6, o + 6, 56), fill=(200, 204, 208)); d.rectangle((o + 10, 16, o + 13, 53), fill=K); d.rectangle((o + 8, 8, o + 15, 10), fill=(230, 190, 70)); d.rectangle((o + 11, 38, o + 12, 39), fill=(240, 200, 80))
    d.line((o + 18, 59, o + 48, 59), fill=K, width=4); d.line((o + 35, 44, o + 35, 58), fill=K, width=4); d.rectangle((o + 25, 40, o + 43, 45), fill=K); d.line((o + 25, 40, o + 43, 40), fill=(92, 84, 100)); d.line((o + 42, 42, o + 48, 20), fill=K, width=6); d.line((o + 22, 38, o + 29, 50), fill=(110, 106, 120), width=3); d.ellipse((o + 25, 47, o + 33, 55), fill=K)
    return m
def trainer(y):
    P = json.load(open(R / "assets/sprites/people.json", encoding="utf8")); C, N = P["cell"], P["cols"] * P["rows"]; f = P["people"]["lifter"]["front"]; s, f = divmod(f, N); c, r = f % P["cols"], f // P["cols"]
    m = Image.open(R / f"assets/sprites/people-{s}.png").convert("RGBA").crop((c * C, r * C, c * C + C, r * C + C)); b = m.getbbox(); w = C // 2
    for yy in range(b[1] + 12, b[1] + 48):
        for xx in range(C):
            if abs(xx - w) > (13 if yy < b[1] + 24 else 10): m.putpixel((xx, yy), (0, 0, 0, 0))
    o = Image.new("RGBA", (112, 96)); o.alpha_composite(m, (56 - w, 93 - b[3])); d = ImageDraw.Draw(o); INK, SK, SD, IR = (46, 34, 47), (230, 160, 116), (166, 92, 62), (62, 56, 70); top = 93 - b[3] + b[1]
    for s in (-1, 1):
        d.line((56 + s * 13, top + 17, 56 + s * 20, top + 4), fill=INK, width=9); d.line((56 + s * 20, top + 4, 56 + s * 18, y), fill=INK, width=8); d.line((56 + s * 13, top + 17, 56 + s * 20, top + 4), fill=SK, width=7); d.line((56 + s * 20, top + 4, 56 + s * 18, y), fill=SK, width=6)
    d.rectangle((8, y - 1, 103, y + 1), fill=(150, 150, 162)); d.line((8, y + 2, 103, y + 2), fill=INK)
    for s in (-1, 1):
        for q, h in ((39, 11), (44, 11), (49, 7)): d.rectangle((56 + s * q - 2, y - h, 56 + s * q + 2, y + h), fill=IR, outline=INK)
        d.rectangle((56 + s * 18 - 3, y - 3, 56 + s * 18 + 3, y + 3), fill=SD)
    return o
if __name__ == "__main__":
    r = room(); r.save(T / "in_room.png"); r.crop((0, 0, 256, HT)).save(T / "in_bay.png"); r.crop((736, 0, 960, HT)).save(T / "in_mirror.png"); stack().save(T / "in_stack.png"); trainer(16).save(T / "in_up.png")
    s = Image.new("RGB", (1460, 800), (222, 230, 232)); s.paste(r.crop((0, 0, 256, HT)).resize((768, 384), 0)); s.paste(r.crop((736, 0, 960, HT)).resize((672, 384), 0), (780, 0))
    for im, x in ((stack(), 0), (trainer(16), 300)): g = im.resize((im.width * 4, im.height * 4), 0); s.paste(g, (x, 400), g)
    s.save(T / "look.png")
