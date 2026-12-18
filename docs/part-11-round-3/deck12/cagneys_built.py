"""Cagney's as built, from the running game: cagneys-built.png (from the sun deck's door, at the counter, at the window), cagneys-built-round.png (the cake taken, the ladder's chain, from outside, from deck 11)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y, wait, hold_until, wait_js
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 20); D12 = pt.D12; A, B = [], []
b = pt.Browser(stepped=True); snap = lambda: walk.snap(b).convert("RGB")
def sheet(L, n):
    o = Image.new("RGB", (970 * 2, 570 * -(-len(L) // 2)), "white"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(L): x, y = i % 2 * 970, i // 2 * 570; d.text((x + 4, y + 2), t, "black", F); o.paste(im.resize((960, 540), 0), (x, y + 28))
    o.save(OUT / n)
try:
    b.open("?reset&play&at=funnel&regions=1,2,3,4,5,6,7,8&did=bb1,bb5", start=None); wait(0.6)
    for m, t in ((165.6, "at its door"), (168.0, "by the ladder"), (171.0, "at the counter"), (172.6, "at the window")): b.teleport(exact_x(m), D12); wait(1.1); b.hold("right", 0.04); wait(0.7); A.append((t, snap()))
    b.teleport(exact_x(168.71), D12); wait(0.8); B.append(("at the cake", snap())); b.tap("e"); wait(1.6); print("carry", b.eval(f"{S}.world.carry?.kind")); B.append(("the cake taken", snap()))
    b.teleport(exact_x(170), floor_y(11)); wait(1.2); B.append(("from deck 11", snap()))
    b.teleport(exact_x(160.5), D12); wait(1.2); B.append(("from the sun deck", snap())); print(b.errors[:3])
finally: b.close()
sheet(A, "cagneys-built.png"); sheet(B, "cagneys-built-round.png")
