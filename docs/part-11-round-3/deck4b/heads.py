"""Deck 4's tries' heads against her and the cast's kids, on the head ruler (a line every 4 px, the bold one at 16),
at the cast's scale, as tools/check_people.py --heads draws them. Also each figure's height."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "assets/source/people/tries-deck4"
SCALE = {"towel_steward": 1, "minibar": 1, "plumber": 1, "watch_late": 1, "tourist": 1, "pj_boy": 0.72, "pj_girl": 0.72}
meta = json.load(open(ROOT / "assets/sprites/people.json"))
sheet = Image.open(ROOT / "assets/sprites/people.png").convert("RGBA")
def cast(name):
    i, c = meta["people"][name]["stand"], meta["cell"]
    per = sheet.width // c
    return sheet.crop(((i % per) * c, (i // per) * c, (i % per + 1) * c, (i // per + 1) * c))
her = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
figs = [("HER", her)]
for n, k in SCALE.items():
    im = Image.open(T / n / "east.png").convert("RGBA"); im = im.crop(im.getbbox())
    if k != 1:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
    figs.append((n, im))
for n in ("kid", "splash_king", "splash_knight", "rc_boy"):
    figs.append((n + "*", cast(n)))
zoom, w, h = 6, 40, 34
out = Image.new("RGB", (len(figs) * w * zoom, h * zoom + 16), (200, 225, 240))
d = ImageDraw.Draw(out)
for k, (n, img) in enumerate(figs):
    box = img.getbbox(); mid = (box[0] + box[2]) // 2
    c = img.crop((mid - w // 2, box[1], mid + w // 2, box[1] + h)).resize((w * zoom, h * zoom), Image.NEAREST)
    out.paste(c, (k * w * zoom, 0), c)
    d.text((k * w * zoom + 2, h * zoom + 2), f"{n} {box[3]-box[1]}", fill=(0, 0, 0))
for y in range(0, h, 4):
    d.line([(0, y * zoom), (out.width, y * zoom)], fill=(255, 200, 0) if y == 16 else (120, 140, 160), width=2 if y == 16 else 1)
out.save(Path(__file__).parent / "heads.png"); print(Path(__file__).parent / "heads.png")
