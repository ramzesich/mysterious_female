"""The scooter lady's wash as the user asked: in her dash against eating a tangerine. The running game, one spot: in her way, the dash as it
is, eating as it is, and the dash at a few lighter levels (r33-scooter.png, 5x)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt, walk  # noqa: E402
OUT = Path(__file__).resolve().parent; S = "window.__ship"; M = f"{S}.world.movers.find(m => m.def?.id === 'haz_scooter_9')"; P = f"{M}.people[0]"
b = pt.Browser(stepped=True, closeups=False); tiles = []
def shot(label):
    f = walk.snap(b); x, vx, vy = b.eval(f"[{P}.x, {S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); fy = 848 - int(vy); cx = int(x - vx)
    k = b.eval(f"+({P}.washK ?? 0).toFixed(3)"); tiles.append((f"{label}  {round(k * 100)}%", f.crop((cx - 48, fy - 84, cx + 48, fy + 8)))); print(label, k, b.eval(f"[{P}.eating, {P}.brakedAt !== undefined, {P}.blocking]"))
try:
    b.open("?play&at=scooter9&cards=all&tangerines=infinite&stay", start=None); b.wait(1.0)
    for _ in range(600):
        b.advance(1 / 60, draw=False)
        if 85 < b.eval(f"{P}.x / 48 - 10") < 88: break
    b.eval(f"{S}.player.body.reset({P}.x - 70, 848)"); b.wait(0.8); shot("in her way")
    print("deck 9, those she meets, their wash out of her way:", b.eval(f"{S}.world.people.list.filter(p => p.on && p.route === 'inside' && Math.abs(p.y - 848) < 6 && (p.blocking !== undefined || p.inWay !== undefined || p.touch)).map(p => [p.id, +(p.x / 48 - 10).toFixed(1), {S}.highlight.figureLevel(p).k])"))
    lv = b.eval(f"{S}.highlight.figureLevel({P}).k"); print("the place's level", lv)
    b.key("right", True) if b.eval(f"{S}.player.x < {P}.x") else b.key("left", True)
    b.tap("d"); b.wait(0.45); b.key("right", False); b.key("left", False); shot("dash, now")
    b.wait(4); b.eval(f"{S}.player.body.reset({P}.x - 70, 848)"); b.wait(0.3); b.eval(f"{P}.washBy = 0.6"); b.key("right", True); b.tap("d"); b.wait(0.45); b.key("right", False); shot("dash, as when she eats"); b.eval(f"{P}.washBy = undefined")
    b.wait(4)
    b.eval(f"{S}.player.body.reset({P}.x - 60, 848)"); b.wait(0.2); b.eval(f"{S}.player.setFlipX(false)"); b.tap("f")
    for _ in range(240):
        b.advance(1 / 60, draw=False)
        if b.eval(f"!!{P}.eating"): break
    b.wait(1.2); shot("eating, now")
    raw = Image.open
finally: b.close()
font = ImageFont.truetype("arial.ttf", 22); s = Image.new("RGB", (len(tiles) * 490, 500), (40, 44, 60)); d = ImageDraw.Draw(s)
for i, (t, c) in enumerate(tiles): s.paste(c.resize((480, 460), Image.NEAREST), (i * 490 + 5, 36)); d.text((i * 490 + 10, 6), t, fill=(255, 230, 120), font=font)
s.save(OUT / "r33-scooter.png")
