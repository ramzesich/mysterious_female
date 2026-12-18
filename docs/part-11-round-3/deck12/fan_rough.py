"""Row 56, a rough from the fan's own pictures (nothing generated): what the leap from the screen into her way looks like in a side view.
12AE: she lands with her back still to us. 12AF: she turns round to us in the air. Run from tools/: python ../docs/part-11-round-3/deck12/fan_rough.py"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw, ImageFont
WALL = (0xE9, 0xDF, 0xCC); P = json.load(open(R / "assets/sprites/people.json"))
def frame(n):
    per = P["rows"] * P["cols"]; s = Image.open(R / f"assets/sprites/people-{n // per}.png").convert("RGBA") if (R / "assets/sprites/people-0.png").exists() else Image.open(R / "assets/sprites" / (["people.png"] + [f"people-{i}.png" for i in range(1, 9)])[n // per]).convert("RGBA")
    k = n % per; c = P["cell"]; w, h = (c if isinstance(c, list) else (c, c)); x, y = k % P["cols"] * w, k // P["cols"] * h
    im = s.crop((x, y, x + w, y + h)); return im.crop(im.getbbox())
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=shuffle12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1)
    b.teleport(exact_x(96.75), floor_y(12)); b.wait(1.2); b.hold("left", 0.1); b.wait(1.0)
    w = walk.js(b, "(() => { const p = window.__ship.world.people.list?.find(q => q.id === 'amb_champs_b') ?? window.__ship.world.story.who('amb_champs_b'); p.sprite.setVisible(false); const v = window.__ship.cameras.main.worldView; return [v.x, v.y, p.sprite.x, p.sprite.y, window.__ship.player.x]; })()"); print(w)
    b.eval("window.__ship.world.story.who('amb_champs_b').sprite.setAlpha(0)")
    bg = walk.snap(b).convert("RGBA")
finally:
    b.close()
vx, vy = round(w[0]), round(w[1]); fx = round(w[2]) - vx; floor = 416 - vy
back, front = frame(P["people"]["champs_b"]["back"]), frame(P["people"]["champs_b"]["front"]); print(back.size, front.size, bg.size, fx, floor)
def washed(im, k):
    o = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, WALL), k).convert("RGBA"); o.putalpha(im.getchannel("A")); return o
def scene(im, up, low, wash, flash):
    s = bg.copy()
    if flash:
        x0, y0 = round(exact_x(94.1)) - vx - 4, 0
        px = s.load(); g = [(x, y) for x in range(fx - 45, fx + 60) for y in range(floor - 110, floor - 40) if px[x, y][1] > px[x, y][0] + 25 and px[x, y][1] > px[x, y][2] + 25 ]
        xs = [a for a, _ in g]; ys = [c for _, c in g]; f = Image.new("RGBA", s.size); ImageDraw.Draw(f).rectangle((min(xs), min(ys), max(xs), max(ys)), fill=(255, 250, 200, 150)); s = Image.alpha_composite(s, f)
    im = washed(im, wash) if wash else im
    s.alpha_composite(im, (fx - im.width // 2, floor + low - up - im.height)); return s.crop((fx - 62, floor - 118, fx + 112, floor + 14))
F = ImageFont.load_default(24); Z = 3
rows = [("12AE: she keeps her back to us", [("1. Watching, faded, walked past", back, 0, -2, .2, 0), ("2. Goal! She leaps", back, 12, 0, 0, 1), ("3. Lands in the way, 1.5 s", back, 0, 1, 0, 0), ("4. Steps back, watching", back, 0, -2, .2, 0)]),
        ("12AF: she spins round to us in the leap", [("1. Watching, faded, walked past", back, 0, -2, .2, 0), ("2. Goal! She leaps, spinning", front, 12, 0, 0, 1), ("3. Lands in the way, 1.5 s", front, 0, 1, 0, 0), ("4. Turns, steps back, watching", back, 0, -2, .2, 0)])]
W, H = 174 * Z, 132 * Z; o = Image.new("RGB", (W * 4 + 30, (H + 76) * 2), (28, 30, 40)); d = ImageDraw.Draw(o)
for r, (t, ps) in enumerate(rows):
    y = r * (H + 76); d.text((8, y + 6), t, fill=(255, 220, 90), font=F)
    for i, (l, *a) in enumerate(ps):
        o.paste(scene(*a).convert("RGB").resize((W, H), Image.NEAREST), (i * (W + 10), y + 70)); d.text((i * (W + 10) + 8, y + 38), l, fill=(255, 255, 255), font=F)
o.save(Path(__file__).with_name("fan-rough.png")); print(o.size)
