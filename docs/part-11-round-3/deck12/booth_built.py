"""Cagney's couple in the game: booth-built.png (a round of theirs, her dash, a tangerine)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18); D12 = pt.D12; A = []; b = pt.Browser(stepped=True)
key = lambda n: b.eval(f"{S}.world.people.byId.{n}.sprite.anims.currentAnim?.key.split('-').pop()")
def snap(t): v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); x, y = round(exact_x(171.0) - v[0]), round(300 - v[1]); A.append((f"{t}: {key('amb_cagneys_her')} / {key('amb_cagneys_him')}", walk.snap(b).convert("RGB").crop((x, y, x + 160, y + 124))))
try:
    b.open("?reset&play&at=cagneys&tangerines=infinite", start=None); b.teleport(exact_x(171.5), D12); b.hold("right", 0.04); wait(0.8); seen = set()
    for k in range(9): snap(f"{k * 1.1:.1f} s"); wait(1.1)
    for _ in range(40): seen |= {("her", key("amb_cagneys_her")), ("him", key("amb_cagneys_him"))}; wait(0.4)
    print(sorted(seen)); b.eval(f"{S}.lastMishap = null"); b.key("right", True); wait(0.05); b.tap("d"); wait(0.3); snap("her dash"); wait(0.3); b.key("right", False); wait(1.2)
    b.teleport(exact_x(170.9), D12); b.hold("right", 0.03); wait(0.3); b.tap("f"); wait(0.35); snap("a tangerine"); wait(1.2); snap("it lies"); print(b.eval(f"{S}.lastMishap"), b.eval(f"{S}.loose.all.length"), b.errors[:3])
finally: b.close()
o = Image.new("RGB", (4 * 486, 3 * 398), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(A): x, y = i % 4 * 486, i // 4 * 398; d.text((x + 4, y + 2), t, "black", F); o.paste(im.resize((480, 372), 0), (x, y + 24))
o.save(OUT / "booth-built.png")
