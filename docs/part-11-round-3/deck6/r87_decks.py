"""Row 87: the sticker door's jet seen from deck 5 (a jump under it) and deck 7, mid-jet. -> r87-decks.png"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, D6, D7, wait  # noqa: E402

S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_doorjet_6')"
OUT = Path(__file__).resolve().parent


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        for y, jump in ((D5, True), (D7, False), (D7 - 20, False)):
            b.eval(f"{S}.spawnAt({{x: {walk.x_of(42)}, y: {y}, route: 'inside'}})")
            wait(1.0)
            for _ in range(600):
                if b.eval(f"{M}.where({S}.time.now)[0]") == "jet":
                    break
                b.advance(1 / 60, draw=False)
            if jump:
                b.key("space", True); b.advance(0.25, draw=False); b.key("space", False)
            else:
                b.advance(0.25, draw=False)
            print(b.state()); shots.append(walk.snap(b))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = shots[0].size
    out = Image.new("RGB", (w * 2, h * 2 * 2))
    for i, s in enumerate(shots):
        out.paste(s.resize((w * 2, h * 2), Image.NEAREST), (0, i * h * 2))
    out.save(OUT / "r87-decks.png")


if __name__ == "__main__":
    main()
