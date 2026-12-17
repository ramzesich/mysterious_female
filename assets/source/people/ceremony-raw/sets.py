"""The ceremony's start pictures (12V, the user, 2026-12-17), from the game's own sheets, each on a flat ground none of their colours is near: 96 x 104, feet on row 99, their middle at column 48.
The couple (couple.png): 128 x 104, the groom at column 53, the bride at 75, as they stand at the altar."""
import json
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; S = H.parents[3] / "assets/sprites"
m = json.loads((S / "people.json").read_text(encoding="utf8")); SH = [Image.open(S / s).convert("RGBA") for s in m["sheets"]]; P = m["people"]
h = json.loads((S / "her.json").read_text(encoding="utf8")); HER = Image.open(S / "her.png").convert("RGBA"); C = h["cell"]
BLUE, GREEN = (64, 110, 200, 255), (0, 190, 60, 255)
def fr(n, flip=False):
    y = n // m["cols"] * 80
    for s in SH:
        if y < s.height: i = s.crop((n % m["cols"] * 80, y, n % m["cols"] * 80 + 80, y + 80)); return i.transpose(0) if flip else i
        y -= s.height
def her(n): x, y = n % h["cols"] * C, n // h["cols"] * C; return HER.crop((x, y, x + C, y + C))
def one(name, pic, ground, w=96, dx=0):
    i = Image.new("RGBA", (w, 104), ground); i.alpha_composite(pic, ((w - pic.width) // 2 + dx, 100 - pic.height)); i.save(H / f"{name}.png"); return i
out = [one("bride", fr(P["wed_bride"]["stand"], True), BLUE), one("groom", fr(P["wed_groom"]["stand"]), BLUE), one("old", fr(P["wed_guest_a"]["stand"]), BLUE), one("young", fr(P["wed_guest_d"]["stand"]), GREEN),
       one("mint", fr(P["wed_guest_c"]["stand"]), BLUE), one("hat", fr(P["wed_guest_b"]["stand"], True), GREEN), one("her", her(h["frames"]["stand"]), GREEN), one("her-apex", her(h["frames"]["apex"]), GREEN)]
c = Image.new("RGBA", (128, 104), BLUE); c.alpha_composite(fr(P["wed_groom"]["stand"]), (13, 20)); c.alpha_composite(fr(P["wed_bride"]["stand"], True), (35, 20)); c.save(H / "couple.png"); out.append(c)
if __name__ == "__main__":
    o = Image.new("RGB", (sum(i.width * 2 + 4 for i in out), 208)); x = 0
    for i in out: o.paste(i.convert("RGB").resize((i.width * 2, 208), 0), (x, 0)); x += i.width * 2 + 4
    o.save(H / "tries/sets.png")
