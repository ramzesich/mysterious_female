"""Le Bistro's anniversary couple as built, recorded from the running game: couple-built.gif (one round, 15 a second), couple-built.png (the
full view hand in hand and at the kiss; her dash past them, a tangerine past them)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; P = f"{S}.world.people.list.find(p => p.id === 'amb_bistro_pair' || p.def?.id === 'amb_bistro_pair')"
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18); b = pt.Browser(stepped=True); snap = lambda: walk.snap(b).convert("RGB")
clip = lambda: b.eval(f"{P}.sprite.anims.currentAnim?.key + ' ' + {P}.sprite.anims.currentFrame?.index")
try:
    b.open("?reset&play&at=bistro&cards=all&tangerines=infinite", start=None); wait(1)
    print("at", b.eval(f"[{P}.sprite.x, {P}.sprite.y, {P}.sprite.depth]"), b.state()["x"] / 48 - 10)
    b.teleport(exact_x(204.3), pt.D12); wait(0.5); seen, fr, kiss, t = [], [], None, 0
    for _ in range(int(8.2 * 15)):
        im = snap(); c = clip(); seen.append(c); v = b.eval(f"{S}.cameras.main.worldView.x"); x = round(10339 - v); fr.append(im.crop((x - 30, 70, x + 118, 186)).resize((592, 464), 0))
        if c.endswith("kiss 9"): kiss = im
        b.advance(1 / 15) if hasattr(b, "advance") else wait(1 / 15)
    runs = []
    for c in seen:
        k = c.split()[0]; (runs.append([k, 1]) if not runs or runs[-1][0] != k else runs[-1].__setitem__(1, runs[-1][1] + 1))
    print([(k, round(n / 15, 2)) for k, n in runs])
    A = [("hand in hand", snap()), ("the kiss", kiss)]
    b.teleport(exact_x(203.6), pt.D12); wait(0.3); b.tap("right"); b.tap("d"); wait(0.45); A.append(("her dash past them", snap())); print("dash:", clip()); wait(1)
    b.teleport(exact_x(204.3), pt.D12); wait(0.3); b.tap("f"); wait(0.35); A.append(("a tangerine past them", snap())); wait(1.5); print("tangerine:", clip(), b.eval(f"{S}.loose.all.map(t => Math.round(t.img.x / 48 * 10) / 10 - 10)"), b.errors[:3])
finally: b.close()
fr[0].save(OUT / "couple-built.gif", save_all=True, append_images=fr[1:], duration=70, loop=0)
o = Image.new("RGB", (970 * 2, 566 * 2), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(A): d.text((i % 2 * 970 + 6, i // 2 * 566 + 2), t, "black", F); o.paste(im.resize((960, 540), 0), (i % 2 * 970, i // 2 * 566 + 24))
o.save(OUT / "couple-built.png")
