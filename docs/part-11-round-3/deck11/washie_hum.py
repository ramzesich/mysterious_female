"""His song over one of her idles, "♪ washie, washie…", in the game's view: washie-hum.png.    python docs/part-11-round-3/deck11/washie_hum.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=cafe11&did=washie", start=None)
    b.wait(1.0)
    b.eval("window.__r = Math.random; Math.random = () => 0.1; 1")
    for _ in range(200):
        b.advance(0.1, draw=False)
        if b.eval(f"{S}.alert.visible && {S}.alert.text.includes('washie')"):
            break
    b.eval("Math.random = window.__r; 1")
    b.wait(0.3)
    im = walk.snap(b)
    im.resize((960, 540), 0).save(Path(__file__).resolve().parent / "washie-hum.png")
    im.crop((190, 60, 350, 170)).resize((960, 660), 0).save(sys.argv[1] + "/hum.png")
finally:
    b.close()
