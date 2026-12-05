"""Magnum's with its props at 12% (as before) and the new pianist at 12% together (the user, 2026-12-05: "Show me 12% for
both the old props and the pianist together"). The props swapped in `worldLayer` and checked, the barman's wash 12%.

    python docs/part-11-round-3/deck7/mag_both12.py
Into docs/part-11-round-3/deck7/mag-both12.png (3x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import playtest as pt  # noqa: E402
import mag_compare as mc  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402

S = mc.S
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=cork7", start=None)
    wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(131.5)}, y: {D7}, route: 'inside'}})")
    wait(1.0)
    b.eval(f"{S}.load.spritesheet('pw12', 'docs/part-11-round-3/deck7/piano-cells-12.png', {{ frameWidth: 96, frameHeight: 64 }}); {S}.load.start()")
    for _ in range(50):
        if b.eval(f"{S}.textures.exists('pw12')"):
            break
        wait(0.1)
    box = mc.BOX
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(box[0] + box[2]) // 2}, {D7 - 60}); }})()")
    print("props swapped:", mc.props(b, True))
    mc.pianist(b, "pw12")
    im = mc.shot(b)
    print("errors:", b.errors[-3:])
finally:
    b.close()
im.resize((im.width * 3, im.height * 3), 0).save(mc.OUT / "mag-both12.png")
