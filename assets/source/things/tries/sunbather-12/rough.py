"""Two starts for deck 12's sunbather on the ship's lounger, 96 x 72, the lounger's feet on the bottom row: A the old lady's approved reading still
(her proportions) on the lounger; B the old sunbather cut off his bed, his body at 0.78 and his head whole, on the lounger with his yellow towel."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
R = H.parents[4]
d = json.load(open(R / "assets/ship/ship.json", encoding="utf8"))["frames"]["sunlounger-long"]["frame"]
bed = Image.open(R / "assets/ship/ship.png").convert("RGBA").crop((d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"]))
W, HT, LX = 96, 72, 7
def base():
    im = Image.new("RGBA", (W, HT), (0, 0, 0, 0)); im.alpha_composite(bed, (LX, HT - 32)); return im
a = base()
lady = Image.open(R / "assets/source/people/oldlady2-raw/stills/read.png").convert("RGBA"); print(lady.size, lady.getbbox())
a.alpha_composite(lady, (0, HT - lady.height)); a.save(H / "rough-a.png")
s = Image.open(R / "assets/source/things/sunbather-3.png").convert("RGBA")
m = s.copy(); p = m.load()
for y in range(m.height):
    for x in range(m.width):
        r, g, b_, al = p[x, y]
        yellow = r > 150 and g > 120 and b_ < 90
        grey = abs(r - g) < 26 and abs(g - b_) < 30 and not (12 <= x <= 26 and 12 <= y <= 28)
        if al and (yellow or grey): p[x, y] = (0, 0, 0, 0)
b = base(); g = ImageDraw.Draw(b)
top = HT - 32
g.line([(LX + 5, top - 1), (LX + 30, top + 16), (LX + 78, top + 16)], fill=(235, 180, 40, 255), width=3)
body = m.resize((round(m.width * .78), round(m.height * .78)), Image.NEAREST)
by = top + 17 - round(47 * .78)
b.alpha_composite(body, (LX + 4, by))
head = m.crop((11, 12, 27, 29)).resize((18, 19), Image.NEAREST)
b.alpha_composite(head, (LX + 11, by + 7)); b.save(H / "rough-b.png")
o = Image.new("RGBA", (192, 72), (120, 170, 205, 255)); o.alpha_composite(a, (0, 0)); o.alpha_composite(b, (96, 0))
o.resize((1152, 432), Image.NEAREST).save(H / "rough-both.png")
