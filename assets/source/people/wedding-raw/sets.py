"""The wedding party's own pictures (the user, 2026-12-17): the start pictures of the planner with the cake's tray and of the couple, from the game's own sheets.
planner-rough.png: the planner's stand on flat green, the tray where Bumbusik holds it (its foot 31 px up, its middle 14 px ahead) a flat magenta shape the game's own tray and cake go over.
couple-a.png: the couple as they wait, 34 px apart, facing each other, on flat blue; couple-rough.png: the two side by side, facing left."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; P = ROOT / "assets/sprites"
m = json.loads((P / "people.json").read_text(encoding="utf8")); SH = [Image.open(P / s).convert("RGBA") for s in m["sheets"]]
GREEN, MAG, BLUE = (0, 190, 60, 255), (255, 0, 255, 255), (64, 110, 200, 255)
def fr(n, flip=False):
    y = n // m["cols"] * 80
    for s in SH:
        if y < s.height: i = s.crop((n % m["cols"] * 80, y, n % m["cols"] * 80 + 80, y + 80)); return i.transpose(0) if flip else i
        y -= s.height
W = m["people"]
p = Image.new("RGBA", (96, 84), GREEN); p.alpha_composite(fr(W["planner"]["stand"]), (0, 2)); ImageDraw.Draw(p).rectangle((41, 46, 70, 50), fill=MAG); p.save(H / "planner-rough.png")
a = Image.new("RGBA", (112, 84), BLUE); a.alpha_composite(fr(W["wed_groom"]["stand"]), (0, 2)); a.alpha_composite(fr(W["wed_bride"]["stand"], True), (34, 2)); a.save(H / "couple-a.png")
c = Image.new("RGBA", (112, 84), BLUE); c.alpha_composite(fr(W["wed_groom"]["stand"], True), (4, 2)); c.alpha_composite(fr(W["wed_bride"]["stand"], True), (20, 2)); c.save(H / "couple-rough.png")
o = Image.new("RGBA", (1600, 420), "white")
for k, i in enumerate((p, a, c)): o.paste(i.resize((i.width * 5, i.height * 5), 0), (k * 480 - (60 if k else 0), 0))
o.save(H / "tries/sets.png")
