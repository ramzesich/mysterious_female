"""Magnum's props at 8% (the user, 2026-12-05: "No, doesn't work. Let's make the props 8%"), the pianist beside them at
8, 12 and 20%. No 8% twin of the props is built yet: each picture is two shots, the props at 12% and in their own
colours (swapped in `worldLayer` and checked), mixed two thirds of the way to the 12% one; the pianist the same picture
in both, so he is as given; the barman's wash 8%.

    python docs/part-11-round-3/deck7/mag_props8.py
Into docs/part-11-round-3/deck7/mag-props8.png (3x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import mag_compare as mc  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402

S = mc.S
b = pt.Browser(stepped=True)
out = []
try:
    b.open("?play&at=cork7", start=None)
    wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(131.5)}, y: {D7}, route: 'inside'}})")
    wait(1.0)
    for k in (8, 12):
        b.eval(f"{S}.load.spritesheet('pw{k}', 'docs/part-11-round-3/deck7/piano-cells-{k}.png', {{ frameWidth: 96, frameHeight: 64 }})")
    b.eval(f"{S}.load.start()")
    for _ in range(50):
        if b.eval(f"['pw8','pw12'].every(k => {S}.textures.exists(k))"):
            break
        wait(0.1)
    box = mc.BOX
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(box[0] + box[2]) // 2}, {D7 - 60}); }})()")
    for k, sheet in ((8, "pw8"), (12, "pw12"), (20, "pianist")):
        mc.pianist(b, sheet)
        # (The pianist's own frame held for both shots, so the mix does not blend two of his poses.)
        b.eval(f"(() => {{ const t = {S}.world.things.find(t => t.id === 'amb_pianist_mag').img; t.setActive(false); t.setFrame(0); }})()")
        mc.props(b, True)
        a12 = mc.shot(b)
        mc.props(b, False)
        a0 = mc.shot(b)
        out.append((k, Image.blend(a0, a12, 2 / 3)))
    print("errors:", b.errors[-3:])
finally:
    b.close()
w, h = out[0][1].size
Z = 3
g = Image.new("RGB", (w * Z, len(out) * (h * Z + 20)), (255, 255, 255))
d = ImageDraw.Draw(g)
for i, (k, im) in enumerate(out):
    y = i * (h * Z + 20)
    d.text((4, y + 4), f"{'JKL'[i]}. props 8%, the pianist {k}%", fill=(0, 0, 0))
    g.paste(im.resize((w * Z, h * Z), Image.NEAREST), (0, y + 18))
g.save(mc.OUT / "mag-props8.png")
