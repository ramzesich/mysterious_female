"""M1's kind found elsewhere: deck 5's paper rounds (`Skimmer.under`, `src/world/movers.js`) make her slip on deck 4
when she jumps under a sheet lying on deck 5. Jumps on deck 4 under the rounds until a paper hit plays, and shoots the
game's full view (renderer snapshot) at the frame it is called, then a second later.

    python docs/part-11-round-3/deck6/m1_papers_shot.py
Into docs/part-11-round-3/deck6/m1-papers-hit.png, m1-papers-after.png.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt                         # noqa: E402
import walk                                   # noqa: E402
from playtest import exact_x, floor_y, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval("window.__noRespawnGrace = true")
        fy = floor_y(4)
        K = f"{S}.world.movers.find(m => m.def?.id === 'haz_papers_5b')"
        # The paperwoman 5 m short of the door at 3597 (her round's second), sending its paper as she jumps under its
        # way on deck 4, at a few places along it.
        for x in range(3380, 3590, 12):
            b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {x}, y: {fy}, route: 'inside'}})")
            wait(0.4)
            b.eval(f"(k => {{ k.x = 3357; k.dir = 1; k.until = 0; k.next = 0; k.flicking = false; }})({K}); {S}.lastMishap = null")
            b.key("space", True)
            for i in range(90):
                if i == 27:
                    b.key("space", False)
                b.advance(1 / 60)
                hit = b.eval(f"{S}.lastMishap?.id ?? null")
                if hit in ("4a", "4b"):
                    b.advance(1 / 60, draw=True)
                    walk.snap(b).save(OUT / "m1-papers-hit.png")
                    for _ in range(60):
                        b.advance(1 / 60)
                    b.advance(1 / 60, draw=True)
                    walk.snap(b).save(OUT / "m1-papers-after.png")
                    print("hit", hit, "at x", x, "on deck 4; her y", b.eval(f"{S}.player.y"))
                    return
                if hit:
                    break
            b.key("space", False)
            if hit:
                wait(8)
        print("no paper hit found")
    finally:
        b.close()


if __name__ == "__main__":
    main()
