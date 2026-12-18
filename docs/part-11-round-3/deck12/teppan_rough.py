"""Teppanyaki now and two flat roughs with the game's own people: teppan-rough.png (12BO, 12BP), each in two rows of the game's scale x2.5."""
import importlib.util, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import numpy as np
from playtest import exact_x
from PIL import Image, ImageDraw, ImageFont, ImageOps
def load(p, n): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
roughs, sign = load(R / "assets/source/teppanyaki/roughs.py", "teppan_roughs"), load(R / "assets/source/sushi/sign.py", "tube_sign")
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22)
o = round(exact_x(182)) - round(exact_x(172.6)) - 10; now = Image.open(OUT / "asian-now-1x.png").convert("RGBA").crop((o, 14, o + 596, 162))
pj = json.load(open(R / "assets/sprites/people.json")); C = pj["cell"]; sheets = [Image.open(R / f"assets/sprites/people-{i}.png").convert("RGBA") for i in range(2)]
def person(n, face=1):
    i = pj["people"][n]["stand"]; per = pj["cols"] * pj["rows"]; s, k = divmod(i, per); x, y = k % pj["cols"] * C, k // pj["cols"] * C; q = sheets[s].crop((x, y, x + C, y + C)); return q if face > 0 else ImageOps.mirror(q)
at = json.load(open(R / "assets/ship/ship.json"))["frames"]; atlas = Image.open(R / "assets/ship/ship.png").convert("RGBA")
def piece(n): f = at[n]["frame"]; return atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
def stand(im, q, x, up=0): im.alpha_composite(q, (round(10 + x - q.width / 2), 136 - up - q.height))
def scene(room, floor, flame=True):
    a = sign.light(np.array(room), "TEPPANYAKI", 51, 20, 1, (12, 18, 90, 32)); im = now.copy(); ed = im.copy(); im.paste(Image.fromarray(a), (10, 8)); d = ImageDraw.Draw(im); d.rectangle((10, 136, 585, 143), fill=floor[0]); d.rectangle((10, 136, 585, 136), fill=floor[1]); [d.rectangle((x, 136, x, 139), fill=floor[2]) for x in range(10, 586, 8)]
    fr = im.copy()
    for c, n, f in ((163, "teppan_chef_a", 1), (403, "teppan_chef_b", -1)): stand(im, person(n, f), c); im.paste(fr.crop((10 + c - 46, 8 + 94, 10 + c + 47, 136)), (10 + c - 46, 8 + 94))
    for x, n, f in ((163 - 53, "teppan_1", 1), (163 + 53, "teppan_2", -1), (403 - 53, "teppan_3", 1), (403 + 53, "teppan_4", -1)): stand(im, person(n, f), x)
    stand(im, piece("bamboo-box"), 528)       # (the one in the game at 193 m, its container straight on; the old `bamboo` was turned down, 2026-12-15)
    for p, q in ((0, 17), (579, 596)): im.paste(ed.crop((p, 0, q, 148)), (p, 0))
    im.alpha_composite(Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)), (10 + 283 - 42, 137 - 84)); return im
if __name__ == "__main__":
    L = (("now", now), ("12BO   the ship's own today: dark panels, lit lattice hoods, red leather chairs, a blossom panel", scene(roughs.today(), ((196, 186, 168), (222, 214, 198), (168, 158, 142)))), ("12BP   the ship's own before: red and cream bands, steel behind the grills, koi etched in glass", scene(roughs.before(), ((58, 52, 58), (86, 80, 84), (40, 36, 44)))))
    Z = 2.5; w, h = int(596 * Z), int(148 * Z); s = Image.new("RGB", (w, 3 * (h + 30)), "white"); d = ImageDraw.Draw(s)
    for i, (t, im) in enumerate(L): d.text((6, i * (h + 30) + 2), t, "black", F); s.paste(im.convert("RGB").resize((596 * 5, 148 * 5), 0).resize((w, h), Image.BOX), (0, i * (h + 30) + 28))
    s.save(OUT / "teppan-rough.png"); print(s.size)
