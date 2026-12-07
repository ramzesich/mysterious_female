"""Deck 7's play-test, 6: the cat's portrait in the game, walked to from its link, and her double-take. Into pt6-live*.png.

    python docs/part-11-round-3/deck7/pt6_live.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    b.open("?play&stay&at=gallery7", start=None)
    pt.wait(1)
    b.teleport(X(140) + 40, D7)
    pt.wait(0.8)
    walk.snap(b).resize((960, 540), 0).save(HERE / "pt6-live.png")
    b.teleport(X(140), D7)
    for i in range(30):
        pt.wait(0.1)
        a = b.eval(f"{S}.player.anims.currentAnim?.key")
        if a and "look" in a:
            break
    print(i, a, b.eval(f"[{S}.player.x - {X(140)}, {S}.player.y]"))
    walk.snap(b).resize((960, 540), 0).save(HERE / "pt6-live-look.png")
finally:
    b.close()
