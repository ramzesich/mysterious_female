"""The card reader behind the open glass door at the atrium's forward end (the user, 2026-12-13), decks 9 and 10: shut, open
(by E, with her card), shut again behind her. The game's full view each, r9-reader-<deck>.png."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    for deck in (9, 10):
        b.open("?reset&play&at=cadets9&cards=all", start=None)
        b.wait(0.6)
        st = lambda: b.eval(f"(q => ({{ open: q.open, reader: q.behind?.map(i => i.visible) }}))({S}.bulkheads.find(q => q.id === 'part-door-{deck}-82'))")
        shots, states = [], []
        b.teleport(X(82) - 18, floor_y(deck))
        b.tap("right", 0.03)
        b.wait(1.0)
        shots.append(walk.snap(b)); states.append(st())
        b.tap("e")
        b.wait(0.5)
        shots.append(walk.snap(b)); states.append(st())
        b.key("right", True); b.wait(1.2); b.key("right", False); b.wait(0.6)
        states.append(st())
        print(deck, states)
        sheet = Image.new("RGB", (960, 270))
        for i, f in enumerate(shots):
            sheet.paste(f, (480 * i, 0))
        sheet.resize((1920, 540), Image.NEAREST).save(OUT / f"r9-reader-{deck}.png")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
