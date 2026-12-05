"""Magnum's washes compared again, truly this time (the user, 2026-12-05: "So you were showing me the washed props all
this time, when we were comparing the contrast"; `mag_wash.py` and `piano_preview.py` swapped frames in the scene's
list, and the map's props are in `worldLayer`: they never changed). The game as built has the props in their own
colours; here, swapped in `worldLayer` and counted:
  top: the props at 12% (as before), 6% (the mean of 12 and 0), their own colours; the pianist at 20% in all three;
  bottom: the props in their own colours; the pianist at 0, 12, 20, 28%.

    python docs/part-11-round-3/deck7/mag_compare.py
Into docs/part-11-round-3/deck7/mag-compare.png (2x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
BOX = (int(X(111.2)), D7 - 96, int(X(119.4)), D7 + 6)
MAG = f"o => o.texture?.key === 'shipart' && o.x > {X(109)} && o.x < {X(130)} && Math.abs(o.y - {D7}) < 140 && !/^(door|rope|life)/.test(o.frame.name)"


def shot(b):
    wait(0.6)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGB")


def props(b, washed):
    n = b.eval(f"""(() => {{ let n = 0; {S}.worldLayer.list.filter({MAG}).forEach(o => {{
        const base = o.frame.name.replace(/-lt$/, ''); o.setFrame({'base + "-lt"' if washed else 'base'}); n++; }});
      const bar = {S}.world.people.byId['amb_barman_mag']; bar.washAt = {{ x: bar.x, k: {0.12 if washed else 0}, wall: bar.washAt?.wall ?? 0 }};
      return n; }})()""")
    names = b.eval(f"{S}.worldLayer.list.filter({MAG}).map(o => o.frame.name)")
    assert all(n.endswith("-lt") == washed for n in names), names
    return n


def pianist(b, sheet):
    b.eval(f"{S}.world.things.find(t => t.id === 'amb_pianist_mag').img.setTexture('{sheet}', 0)")


def main():
    b = pt.Browser(stepped=True)
    top, bottom = [], []
    try:
        b.open("?play&at=cork7", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(131.5)}, y: {D7}, route: 'inside'}})")
        wait(1.0)
        for k in (0, 12, 28):
            b.eval(f"{S}.load.spritesheet('pw{k}', 'docs/part-11-round-3/deck7/piano-cells{'' if k == 0 else '-' + str(k)}.png', {{ frameWidth: 96, frameHeight: 64 }})")
        b.eval(f"{S}.load.start()")
        for _ in range(50):
            if b.eval(f"['pw0','pw12','pw28'].every(k => {S}.textures.exists(k))"):
                break
            wait(0.1)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 60}); }})()")
        print("props swapped:", props(b, True))
        a12 = shot(b)
        props(b, False)
        a0 = shot(b)
        top = [("props 12%", a12), ("props 6%", Image.blend(a12, a0, 0.5)), ("props in their own colours", a0)]
        for k, sheet in ((0, "pw0"), (12, "pw12"), (20, "pianist"), (28, "pw28")):
            pianist(b, sheet)
            bottom.append((f"pianist {k}%", shot(b)))
        print("errors:", b.errors[-3:])
    finally:
        b.close()
    w, h = top[0][1].size
    Z, cols = 3, 2
    panels = [(f"{'ABC'[i]}. {l} (pianist 20%)", im) for i, (l, im) in enumerate(top)] + [(None, None)] +              [(f"{'PQRS'[i]}. {l} (props in their own colours)", im) for i, (l, im) in enumerate(bottom)]
    rows = (len(panels) + cols - 1) // cols
    g = Image.new("RGB", (cols * (w * Z + 8), rows * (h * Z + 22)), (255, 255, 255))
    d = ImageDraw.Draw(g)
    for i, (label, im) in enumerate(panels):
        if im is None:
            continue
        x, y = (i % cols) * (w * Z + 8), (i // cols) * (h * Z + 22)
        d.text((x + 4, y + 4), label, fill=(0, 0, 0))
        g.paste(im.resize((w * Z, h * Z), Image.NEAREST), (x, y + 18))
    g.save(OUT / "mag-compare.png")


if __name__ == "__main__":
    main()
