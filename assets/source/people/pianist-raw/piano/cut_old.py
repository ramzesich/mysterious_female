"""Today's pianist at Magnum's piano cut out of the running game in their own colours (the user, 2026-12-05: "generate a
nice side looking piano player with their piano. Remove the piano prop"): the reference for the new pair, and the place
behind them (`place.png`) for the preview. Two snapshots, with and without the two; what differs is them.

    python assets/source/people/pianist-raw/piano/cut_old.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageChops  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402

HERE = Path(__file__).resolve().parent
S = "window.__ship"
BOX = (int(X(115.0)), D7 - 76, int(X(115.0)) + 116, D7 + 4)


def shot(b):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGB")


b = pt.Browser(stepped=True)
try:
    b.open("?play&at=cork7", start=None)
    wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(131.5)}, y: {D7}, route: 'inside'}})")
    wait(1.0)
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(116.5)}, {D7 - 60}); }})()")
    # (Their own colours: the piano's frame without its wash, the pianist's wash 0; his clip held on its first frame.)
    b.eval(f"""(() => {{ const s = {S}, p = s.world.people.byId['amb_pianist'];
      p.washAt = {{ x: p.x, k: 0, wall: p.washAt?.wall ?? 0 }};
      p.sprite.anims.pause(); p.sprite.setFrame(p.meta.anims.play[0]);
      window.__piano = [s.world.things.find(t => t.id === 'prop_piano_mag').img];
      window.__piano.forEach(o => o.setFrame(o.frame.name.replace(/-(lt|bg|w20)$/, '')));
      return window.__piano.length; }})()""")
    wait(1.5)
    a = shot(b)
    b.eval(f"{S}.world.people.byId['amb_pianist'].sprite.setVisible(false); window.__piano.forEach(o => o.setVisible(false))")
    wait(0.2)
    z = shot(b)
    print("errors:", b.errors[-3:])
finally:
    b.close()
z.save(HERE / "place.png")
d = ImageChops.difference(a, z).convert("L").point(lambda v: 255 if v > 0 else 0)
cut = a.convert("RGBA")
cut.putalpha(d)
cut.save(HERE / "old.png")
print(cut.getbbox(), cut.size)
