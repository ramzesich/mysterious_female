"""The Sushi Bar now and two flat roughs with the game's own people: sushi-rough.png (12BE, 12BF)."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/sushi")]
import roughs
from playtest import exact_x
from PIL import Image, ImageDraw, ImageFont, ImageOps
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22)
now = Image.open(OUT / "asian-now-1x.png").convert("RGBA"); o = round(exact_x(174)) - round(exact_x(172.6)) - 10; now = now.crop((o, 14, o + 404, 162))   # its row 136 is the floor
pj = json.load(open(R / "assets/sprites/people.json")); C = pj["cell"]; sheets = [Image.open(R / f"assets/sprites/people-{i}.png").convert("RGBA") for i in range(2)]
def person(n, face=1):
    i = pj["people"][n]["stand"]; per = pj["cols"] * pj["rows"]; s, k = (i // per, i % per); x, y = k % pj["cols"] * C, k // pj["cols"] * C; q = sheets[s].crop((x, y, x + C, y + C)); return q if face > 0 else ImageOps.mirror(q)
def stand(im, q, x, up=0): im.alpha_composite(q, (round(10 + x - q.width / 2), 136 - up - q.height))
def scene(room, wood):
    im = now.copy(); ed = im.copy(); im.paste(room, (10, 8)); d = ImageDraw.Draw(im)
    d.rectangle((10, 136, 393, 143), fill=wood[0]); d.rectangle((10, 136, 393, 136), fill=wood[1])
    front = im.crop((10 + 126, 8 + 88, 10 + 258, 136)); stand(im, person("sushi_chef", -1), 192); im.paste(front, (10 + 126, 8 + 88))
    stand(im, person("sushi_teal"), 121); stand(im, person("sushi_green", -1), 265)
    im.paste(PIC, (10 + 290 - PIC.width // 2, 136 - 66 - PIC.height // 2))
    for a, b in ((0, 17), (387, 404)): im.paste(ed.crop((a, 0, b, 148)), (a, 0))
    im.alpha_composite(Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)), (10 + 318 - 42, 137 - 84)); return im
def find():
    """Bumbot's picture out of the shot: its dark frame's box round x 290."""
    p = now.convert("RGB"); xs = [x for x in range(270, 330) if p.getpixel((x, 136 - 66))[2] < 110 and sum(p.getpixel((x, 136 - 66))) < 260]; x0, x1 = min(xs), max(xs); ys = [y for y in range(40, 110) if sum(p.getpixel((x0, y))) < 260]; return now.crop((x0, min(ys), x1 + 1, max(ys) + 1))
PIC = find(); print(PIC.size)
if __name__ == "__main__":      # (the old three are no longer in the sheet: run from 7147816d)
    L = (("now", now), ("12BE   the ship's own: striped counter and canopy, dark panels, yellow stools, a window table", scene(roughs.ship(), ((92, 52, 48), (140, 78, 60)))), ("12BF   a timber bar: a round sea window, a lit shelf of bottles, a split curtain to the galley", scene(roughs.timber(), ((146, 98, 64), (188, 138, 92)))))
    s = Image.new("RGB", (1212, 3 * 474), "white"); d = ImageDraw.Draw(s)
    for i, (t, im) in enumerate(L): d.text((6, i * 474 + 2), t, "black", F); s.paste(im.convert("RGB").resize((1212, 444), 0), (0, i * 474 + 28))
    s.save(OUT / "sushi-rough.png")
