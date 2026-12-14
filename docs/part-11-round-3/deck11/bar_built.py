"""Topsiders' bar as built: the full view, with the mojito on it and carried off it. bar-built.png"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
b = begin(); cells = []
try:
    w = region8(b)
    at(w, 11, 153.6, "right"); b.wait(0.3); cells.append(("now: the mojito on the bar", walk.snap(b)))
    at(w, 11, 155.2, "right"); b.wait(0.3); cells.append(("at the bar (E)", walk.snap(b)))
    b.tap("e"); b.wait(1.5); at(w, 11, 157.2, "left", "cocktail"); b.wait(0.3); cells.append(("carried", walk.snap(b)))
    print(b.eval("window.__errors || []"))
finally:
    b.close()
old = Image.open(OUT.parent / "bar-tall.png").crop((0, 0, 600, 440))
s = Image.new("RGB", (1920, 440 + 8 + 540 + 8), (20, 20, 28)); s.paste(old, (0, 0))
x0, y0 = 250, 62
c = cells[0][1].convert("RGB"); bx = cells[0][1]
ImageDraw.Draw(s).rectangle((0, 0, 90, 34), fill=(186, 226, 250)); ImageDraw.Draw(s).text((8, 4), "before", font=F, fill=(20, 20, 40))
s.paste(c.crop((270, 62, 420, 172)).resize((600, 440), 0), (608, 0)); d = ImageDraw.Draw(s); d.text((616, 4), "now", font=F, fill=(20, 20, 40))
s.paste(cells[2][1].convert("RGB").crop((100, 62, 250, 172)).resize((600, 440), 0), (1216, 0)); d.text((1224, 4), cells[2][0], font=F, fill=(20, 20, 40))
for i in (0, 1): s.paste(cells[i][1].convert("RGB").resize((960, 540), 0), (i * 960, 448)); d.text((i * 960 + 300, 452), ["the full view", "at the bar"][i], font=F, fill=(20, 20, 40))
s.save(OUT.parent / "bar-built.png")
