"""Deck 7's play-test, 7: the Arcade as it is, 180 to 202 m as one strip of the game's own pixels, and the full view. Into pt7-spot*.png.

    python docs/part-11-round-3/deck7/pt7_spot.py"""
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
    b.open("?reset&play&stay&at=deck7", start=None)
    b.teleport(X(190), D7)
    pt.wait(0.8)
    walk.snap(b).resize((960, 540), 0).save(HERE / "pt7-spot.png")
    x0, x1 = int(X(180)), int(X(202))
    o = Image.new("RGB", (x1 - x0, 160))
    for m in (184.5, 193, 199):
        b.teleport(X(m), D7)
        pt.wait(0.5)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(m)}, {D7 - 60}); {S}.player.setAlpha(0); }})()")
        b.advance(0.2, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        o.paste(img.crop((0, int(D7 - 140 - v[1]), 480, int(D7 + 20 - v[1]))), (int(v[0]) - x0, 0))
        b.eval(f"{S}.cameras.main.startFollow({S}.player); {S}.player.setAlpha(1)")
    o.save(HERE / "pt7-strip.png")
    o.resize((o.width * 2, 320), 0).save(HERE / "pt7-strip-2x.png")
    print(b.eval(f"JSON.stringify({S}.world.things.filter(t => Math.abs(t.y - {D7}) < 100 && t.x > {X(180)} && t.x < {X(202)}).map(t => [t.id, t.kind, Math.round((t.x / 48) * 10) / 10]))"))
    print(b.eval(f"JSON.stringify({S}.world.people.list.filter(p => p.y === {D7}).map(p => [p.id, p.who, p.x]).filter(p => p[2] > {X(180)} && p[2] < {X(202)}))"))
    print(X(0), X(186), X(194))
finally:
    b.close()
