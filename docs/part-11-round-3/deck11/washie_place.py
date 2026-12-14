"""Washie's two tries at his spot by the lifts, in the game's own view, in their own colours. washie-place.png."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from caf_mock import *  # noqa: E402,F403

TR = ROOT / "assets/source/people/washie-raw/tries"
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?reset&play&at=buffet&did=bb5", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    lay(b)
    b.eval("window.__mock['m-tiles'].setVisible(true); window.__mock['m-lit'].setVisible(true); window.__washie.setVisible(false)")
    for n, t in (("a", "11AR"), ("b", "11AS")):
        for v in ("west", "south"):
            im = Image.open(TR / n / "Idle/rotations" / f"{v}.png").convert("RGBA")      # (its own colours: the palette turned the cream shirt mint)
            im = im.crop((0, 0, 64, im.getbbox()[3]))
            put(b, f"w-{n}-{v}", im, 9752, F, 8.3)
            view(b, 9708, 1)
            shots.append((t, walk.snap(b)))
            b.eval(f"window.__mock['w-{n}-{v}'].setVisible(false)")
finally:
    b.close()
s = Image.new("RGB", (2 * 724, 2 * 444), (20, 20, 30))
for i, (t, im) in enumerate(shots):
    c = im.crop((170, 58, 350, 168)).resize((720, 440), 0)
    label(c, t)
    s.paste(c, ((i % 2) * 724, (i // 2) * 444))
s.save(OUT / "washie-place.png")
