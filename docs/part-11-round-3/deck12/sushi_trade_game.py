"""The master's trade in the running game: from her hands (sushi-trade-hand.png) and a thrown tangerine (sushi-trade-throw.png), a picture every so many ms."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 13); D12 = pt.D12; C = f"{S}.world.people.byId.amb_sushi_chef"
b = pt.Browser(stepped=True)
def film(n, step, name):
    v0 = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); L = []
    for k in range(n):
        v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); x, y = round(exact_x(178) - v[0]) - 62, round(D12 - v[1]) - 84
        L.append((f"{k * step:.2f} s", walk.snap(b).convert("RGB").crop((x, y, x + 100, y + 88)))); wait(step)
    N = 6; o = Image.new("RGB", (N * 304, -(-n // N) * 282), "white"); d = ImageDraw.Draw(o)
    for k, (t, im) in enumerate(L): p = (k % N * 304, k // N * 282); d.text((p[0] + 2, p[1]), t, "black", F); o.paste(im.resize((300, 264), 0), (p[0], p[1] + 16))
    o.save(OUT / name)
try:
    b.open("?reset&play&at=sushi", start=None); b.eval(f"{S}.save.tangerines = 2; {S}.refreshHud()"); b.teleport(exact_x(178) - 52, D12); wait(1.0); b.tap("e"); film(24, 0.17, "sushi-trade-hand.png"); print(b.eval(f"{S}.save.keeps"), b.eval(f"{C}.state"))
    b.eval(f"{S}.save.keeps = []; {S}.save.flags = {S}.save.flags.filter(f => !f.startsWith('sushi')); {S}.world.refresh()"); wait(1)
    cx = b.eval(f"{C}.x"); b.eval(f"{S}.save.tangerines = 3; {S}.refreshHud()"); b.teleport(cx - 45, D12); b.eval(f"{S}.player.setFlipX(false)"); wait(0.3); b.key("up", True); wait(0.05); b.tap("f"); b.key("up", False)
    for _ in range(60):
        if b.eval(f"{C}.state") == "acting": break
        wait(1 / 60)
    film(24, 0.1, "sushi-trade-throw.png"); wait(2); print(b.eval(f"{S}.save.flags"), b.eval(f"{S}.world.things.find(t => t.id === 'keep_sardines').pick.x"), b.errors[:3])
finally: b.close()
