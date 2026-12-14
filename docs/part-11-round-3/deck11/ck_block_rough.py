"""Three ways the old lady could bar the walk, as roughs from the game's own pictures (ck-block-rough.png): her parasol opened at whoever comes;
her washing on a line; everything she owns in a pile. The old lady is the present one, a stand-in."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
H = Path(__file__).resolve().parent
P, R = H / "cocktail", H.parents[2]
F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
bare, her = (Image.open(P / f"block-{k}.png").convert("RGB") for k in ("bare", "her"))
diff = ImageChops.difference(bare, her).convert("L").point(lambda v: 255 if v > 24 else 0)
box = (215, 100, 265, 168)
bx = Image.new("L", diff.size, 0); bx.paste(diff.crop(box), box[:2])
cut = her.convert("RGBA"); cut.putalpha(bx); cut = cut.crop(bx.getbbox())
def atlas(name, path): 
    d = json.load(open(R / f"{path}.json", encoding="utf8"))["frames"][name]["frame"]
    return Image.open(R / f"{path}.png").convert("RGBA").crop((d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"]))
bed = atlas("sunlounger-long", "assets/ship/ship")
px = lambda n: atlas(n, "assets/sprites/things")
src = lambda p: Image.open(R / p).convert("RGBA")
bags = {k: src(f"assets/ship/horn/lady-{k}.png") for k in ("bag", "handbag", "duffel", "towel")}
lady = {k: src(f"assets/source/people/oldlady/{c}.png") for k, c in (("read", "read/0"), ("look", "glare/5"), ("up", "bolt/5"))}
lady = {k: v.crop(v.getbbox()).resize((round(v.crop(v.getbbox()).width * .8), round(v.crop(v.getbbox()).height * .8)), 0) for k, v in lady.items()}
X, G = 150, 164
def put(im, p, x, up=0, flip=False, turn=0):
    if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    if turn: p = p.rotate(turn, expand=True, resample=0)
    im.alpha_composite(p, (round(x - p.width / 2), round(G - up - p.height)))
def scene():
    im = bare.convert("RGBA"); put(im, bed, X); return im
out = []
a = scene(); put(a, lady["read"], X - 6, 13); put(a, px("parasol-closed"), X + 37); put(a, bags["bag"], X - 54); put(a, cut, X + 82)
out.append(("11O, at rest: her parasol leans by the lounger", a))
a = scene(); put(a, px("parasol-open"), X + 38, 16, turn=-90); put(a, lady["look"], X - 6, 13); put(a, bags["bag"], X - 54); put(a, cut, X + 80)
out.append(("11O, come close or jump: it snaps open", a))
a = scene(); d = ImageDraw.Draw(a)
for x in (X - 52, X + 52): d.rectangle((x - 1, G - 88, x + 1, G - 1), fill=(120, 125, 140, 255))
d.line((X - 52, G - 86, X, G - 82, X + 52, G - 86), fill=(60, 50, 70, 255))
ws = src("assets/ship/balconies/washing-5.png"); print("washing", ws.size)
tw = bags["towel"]; print("towel", tw.size, {k: v.size for k, v in bags.items()})
put(a, lady["read"], X - 6, 13)
for k, (x, c, w, h) in enumerate(((X - 37, (236, 88, 138), 24, 50), (X - 10, (120, 200, 190), 26, 56), (X + 18, (250, 214, 110), 24, 48), (X + 41, (245, 245, 250), 18, 58))):
    d.rectangle((x - w // 2, G - 84, x + w // 2, G - 84 + h), fill=c + (255,), outline=(60, 45, 65, 255))
    for s in range(4, h, 8): d.line((x - w // 2 + 1, G - 84 + s, x + w // 2 - 1, G - 84 + s), fill=tuple(min(255, v + 25) for v in c) + (255,))
put(a, cut, X + 82)
out.append(("11P: her towels hung on a line across the walk", a))
a = scene(); put(a, lady["read"], X - 14, 13)
case = src("assets/source/things/suitcase-rolling.png"); case = case.crop(case.getbbox()); print("case", case.size)
put(a, bags["duffel"], X + 52); put(a, case, X + 50, bags["duffel"].height - 3); put(a, bags["handbag"], X + 47, bags["duffel"].height + case.height - 6); put(a, bags["bag"], X - 54); put(a, cut, X + 92)
out.append(("11Q: all her luggage, piled up beside her", a))
w, h, k = 190, 110, 3
s = Image.new("RGB", (2 * (w * k + 6) - 6, 2 * (h * k + 30)), (20, 20, 28)); d = ImageDraw.Draw(s)
for i, (t, im) in enumerate(out):
    x, y = i % 2 * (w * k + 6), i // 2 * (h * k + 30)
    d.text((x + 4, y + 3), t, font=F, fill=(255, 235, 140))
    s.paste(im.convert("RGB").crop((X - 80, G - 100, X - 80 + w, G - 100 + h)).resize((w * k, h * k), 0), (x, y + 26))
s.save(H / "ck-block-rough.png"); print(s.size)
