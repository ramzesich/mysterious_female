"""The Sushi Bar's three new people in place, with the master's cloud: sushi-people.png (12BJ: the sign in the middle, the cloud over it; 12BK: the sign at the canopy's forward end)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/sushi")]
import numpy as np
import build_sushi as bs, sushi_preview as sp, sushi_rough as sr
from build_atrium import washed
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22); G = np.array((0, 200, 60))
a = np.array(Image.open(R / "assets/source/people/sushi-raw/still.png").convert("RGB")); m = np.abs(a.astype(int) - G).sum(-1) > 12
m[98:128, 32:37] = False; m[98:128, 150:157] &= np.array([[x >= 157 - max(0, y - 106) // 4 for x in range(150, 157)] for y in range(98, 128)])     # (the generated counter's ends: the room has its own)
def part(x0, x1, y0, y1):
    k = np.zeros_like(m); k[y0:y1, x0:x1] = True; return Image.fromarray(np.dstack((a, np.where(m & k, 255, 0).astype(np.uint8))))
CHEF, MAN, LADY, PLATE, TOWER = part(70, 114, 40, 87), part(0, 37, 60, 128), part(153, 192, 60, 128), part(38, 58, 90, 98), part(134, 154, 78, 98)
CLOUD = Image.open(OUT / "cloud.png").convert("RGBA")
def scene(sign):
    w = lambda q: washed(q, 0.08); room = bs.room(*sign); g = bs.glass(room); r = np.array(w(Image.fromarray(room).convert("RGBA"))); r[g] = 0; im = sr.now.copy(); ed = im.copy(); bg = Image.new("RGBA", (384, 128)); bg.paste(sp.SEA, (0, 0)); bg.alpha_composite(Image.fromarray(r)); im.paste(bg, (10, 8))
    d = ImageDraw.Draw(im); d.rectangle((10, 136, 393, 139), fill=(44, 34, 40)); fr = im.copy(); im.alpha_composite(CHEF, (106, 8))
    for x, y, ww, h in ((159, 88, 67, 10), (128, 98, 128, 30)): im.paste(fr.crop((10 + x, 8 + y, 10 + x + ww, 8 + y + h)), (10 + x, 8 + y))
    for q in (MAN, LADY, PLATE, TOWER): im.alpha_composite(w(q), (106, 8))
    im.paste(sr.PIC, (300 - 12, 136 - 66 - 16)); im.alpha_composite(CLOUD, (10 + 194 - 23, 8 + 58 - 8 - 28)); [d.rectangle(b, fill=(255, 255, 255), outline=(46, 34, 47)) for b in ((203, 60, 206, 63),)]
    for p, q in ((0, 17), (387, 404)): im.paste(ed.crop((p, 0, q, 148)), (p, 0))
    her = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)); im.alpha_composite(her, (10 + 322 - 42, 137 - 84)); return im
if __name__ == "__main__":
    scene((145, 4)).convert("RGB").crop((106, 56, 298, 140)).resize((1536, 672), 0).save(OUT / "sushi-people-close.png")
    L = (("12BJ   the three new people; the sign where it is, his cloud over it", scene((192, 5))), ("12BK   the same; the sign moved to the canopy's left end, clear of his cloud", scene((145, 4)))); s = Image.new("RGB", (1212, 2 * 474), "white"); d = ImageDraw.Draw(s)
    for i, (t, im) in enumerate(L): d.text((6, i * 474 + 2), t, "black", F); s.paste(im.convert("RGB").resize((1212, 444), 0), (0, i * 474 + 28))
    s.save(OUT / "sushi-people.png")
