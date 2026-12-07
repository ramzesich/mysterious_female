"""Deck 7's play-test, 5: the easels as they stand, the full view of each. Into pt5-spot-*.png and pt5-spot.png.

    python docs/part-11-round-3/deck7/pt5_spot.py"""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=gallery7", start=None)
    for m, her in ((104.6, 103.0), (132.4, 131.2), (140.0, 141.6), (147.4, 146.0)):
        b.teleport(X(her), D7)
        pt.wait(0.8)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(m)}, {D7 - 70}); }})()")
        b.advance(0.2, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        img.save(HERE / f"pt5-spot-{m:.0f}.png")
        x, y = int(X(m) - v[0]), int(D7 - v[1])
        img.crop((x - 80, y - 130, x + 80, y + 10)).resize((640, 560), 0).save(HERE / f"pt5-spot-{m:.0f}-4x.png")
        b.eval(f"{S}.cameras.main.startFollow({S}.player)")
finally:
    b.close()
ims = [Image.open(HERE / f"pt5-spot-{m}-4x.png") for m in (105, 132, 140, 147)]
o = Image.new("RGB", (1290, 1130), "white")
for i, im in enumerate(ims):
    o.paste(im, (650 * (i % 2), 570 * (i // 2)))
o.save(HERE / "pt5-spot.png")
