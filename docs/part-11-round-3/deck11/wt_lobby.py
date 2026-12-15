"""Deck 11's aft lobby, 193 to 206 m, as the game has it before region 8: wt-lobby.png.    python docs/part-11-round-3/deck11/wt_lobby.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=buffet", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(198.6)}, y: {floor_y(11)}, route: 'inside'}})")
    b.wait(1.2)
    im = walk.snap(b)
    im.resize((im.width * 3, im.height * 3), 0).save(OUT / "wt-lobby.png")
finally:
    b.close()
