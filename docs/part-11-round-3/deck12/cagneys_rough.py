"""Cagney's now and two flat roughs with the game's own people, over the game's view: cagneys-rough.png (12AV, 12AW)."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/cagneys")]
import playtest as pt, walk, roughs
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont, ImageOps
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22); V = []
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=funnel&cards=all", start=None)
    for m in (168.9, 170.0): b.teleport(exact_x(m), pt.D12); wait(1.2); b.eval(f"{S}.player.setVisible(false); 1"); wait(0.1); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); V.append((walk.snap(b).convert("RGBA"), v))
finally: b.close()
X0, TOP, FL = round(exact_x(164)), 288, 416; now = Image.new("RGBA", (484, 144))
for im, v in V: now.paste(im.crop((0, TOP - 8 - v[1] if False else round(TOP - 8 - v[1]), 480, round(TOP - 8 - v[1]) + 144)), (round(v[0]) - X0, 0))
pj = json.load(open(R / "assets/sprites/people.json")); C = pj["cell"]; sheets = [Image.open(R / f"assets/sprites/people-{i}.png").convert("RGBA") for i in range(2)]
def person(n, face=1):
    i = pj["people"][n]["stand"]; per = pj["cols"] * pj["rows"]; s, k = (i // per, i % per); q = sheets[s].crop((k % pj["cols"] * C, k // pj["cols"] * C, k % pj["cols"] * C + C, k // pj["cols"] * C + C)); return q if face > 0 else ImageOps.mirror(q)
at = json.load(open(R / "assets/ship/ship.json"))["frames"]; atlas = Image.open(R / "assets/ship/ship.png").convert("RGBA")
def piece(n, flip=False): f = at[n]["frame"]; q = atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])); return ImageOps.mirror(q) if flip else q
tj = json.load(open(R / "assets/sprites/things.json"))["frames"]; n = next(k for k in tj if k.startswith("wedding-cake")); f = tj[n]["frame"]; CAKE = Image.open(R / "assets/sprites/things.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
def stand(im, q, x, up=0): im.alpha_composite(q, (round(x - q.width / 2), 128 + 8 - up - q.height))
def scene(room, top, chef, cake, pair, door):
    im = now.copy(); im.paste(room, (0, 8)); fr = im.crop((0, 8 + 84, 484, 136))
    stand(im, person("pastrychef", -1), chef, 10); im.paste(fr.crop((top[0], 0, top[1], 44)), (top[0], 92)); stand(im, CAKE, cake, 44)
    stand(im, piece(door), 48); stand(im, person("engineer"), 102)
    if pair: stand(im, piece("steak-booth"), pair - 34, -2); stand(im, piece("steak-booth", True), pair + 34, -2); stand(im, person("cagneys_pearl"), pair - 29); stand(im, person("cagneys_tweed", -1), pair + 29); stand(im, piece("table-dinner"), pair); stand(im, piece("steak-plate"), pair, 27)
    sh = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)); im.alpha_composite(sh, (330 - 42, 136 + 1 - 84)); return im
if __name__ == "__main__":
  L = (("now", now), ("12AV   one restaurant round its open kitchen; the roof ladder in the kitchen's service shaft", scene(roughs.a(), (170, 353), 268, 226, 420, "door-mahogany")),
     ("12AW   a wall: a crew passage with the ladder, then a smaller Cagney's", scene(roughs.b(), (190, 337), 280, 238, 416, "door-crew" if "door-crew" in at else "door-mahogany")))
  o = Image.new("RGB", (1440, 3 * 462), "white"); d = ImageDraw.Draw(o)
  for i, (t, im) in enumerate(L): d.text((6, i * 462 + 3), t, "black", F); o.paste(im.convert("RGB").crop((0, 0, 480, 144)).resize((1440, 432), 0), (0, i * 462 + 30))
  o.save(OUT / "cagneys-rough.png")
