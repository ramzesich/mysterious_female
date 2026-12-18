"""The Sushi Bar as built, from the running game: sushi-built.png (across the room; the trade; from deck 11, from Cagney's, from outside)."""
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
    b.open("?reset&play&at=sushi&tangerines=infinite", start=None); wait(0.6)
    for m, t in ((175.4, "at the window"), (177.4, "at the counter"), (180.0, "by the picture"), (181.4, "at the far end")): b.teleport(exact_x(m), D12); wait(0.9); A.append((t, snap()))
    b.teleport(exact_x(178) - 36, D12); wait(0.5); b.tap("e"); wait(1.2); A.append(("the trade: he takes the tangerine", snap())); wait(1.5); A.append(("he hands it over", snap()))
    b.teleport(exact_x(171), D12); wait(1.0); A.append(("from Cagney's", snap()))
    b.teleport(exact_x(178), floor_y(11)); wait(1.2); A.append(("from deck 11", snap())); print(b.errors[:3])
finally: b.close()
sheet(A, "sushi-built.png")
