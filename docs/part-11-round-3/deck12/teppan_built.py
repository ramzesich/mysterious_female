"""Teppanyaki as built, from the running game: teppan-built.png (the room, the flame with the girl and her dad, the shrimp caught and missed, from deck 11, the Sushi Bar's three in the one style)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y, wait, wait_js
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 20); D12 = pt.D12; A = []; b = pt.Browser(stepped=True); W = f"{S}.world.story"
snap = lambda t: A.append((t, walk.snap(b).convert("RGB")))
try:
    b.open("?reset&play&at=teppanyaki", start=None); b.teleport(exact_x(183.6), D12); wait(1.0); snap("at the sign"); b.teleport(exact_x(187.6), D12); wait(0.6)
    print("flame", wait_js(b, f"{W}.flares[0].lit", 10)); wait(0.12); snap("the flame: she cheers, he leans back"); wait(0.5); snap("half a second on")
    b.teleport(exact_x(187.9), D12); wait(0.2); print("toss", wait_js(b, f"{W}.shrimp.fly?.to === 'right'", 12)); wait(0.3); snap("a shrimp to the friend who catches"); wait(0.25); snap("caught")
    print("toss 2", wait_js(b, f"{W}.shrimp.fly?.to === 'left'", 14)); wait(0.35); snap("a shrimp to the one who misses"); wait(0.4); snap("on the forehead"); wait(1.0)
    b.teleport(exact_x(188), floor_y(11)); wait(1.2); snap("from deck 11"); b.teleport(exact_x(180.9), D12); wait(1.0); snap("the Sushi Bar's three, the game's palette")
    print(b.errors[:3])
finally: b.close()
o = Image.new("RGB", (970 * 2, 420 * -(-len(A) // 2)), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(A): x, y = i % 2 * 970, i // 2 * 420; d.text((x + 4, y + 2), t, "black", F); o.paste(im.resize((960, 540), 0).crop((0, 40, 960, 430)), (x, y + 28))
o.save(OUT / "teppan-built.png")
