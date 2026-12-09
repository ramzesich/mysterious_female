"""Deck 8's lady with the bags: in her way until the tangerine is in her bag, passable from then (the user, 2026-12-09:
"Make her passable not the moment tangerine first hits her, but from the moment it enters the bag").
    python docs/part-11-round-3/deck8_bags_pass.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import wait  # noqa: E402
from build_ship_map import FLOOR_ROW, TILE, exact_x  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
D8 = FLOOR_ROW[8] * TILE
LADY = f"{W}.people.byId['haz_bagslady_8_1']"
Q = f"{W}.movers.find(m => m.def && m.def.id === 'haz_bagslady_8')"


def run(b, after):
    """A tangerine handed to her by the page (as a throw's arrival), then `after` s later Bumbusik runs at her from 35 px."""
    b.open("?reset&play&at=party8&tangerines=infinite", start=None)
    wait(1.0)
    x = exact_x(86.0)
    b.eval(f"(q => {{ const p = q.people[0]; p.x = {x}; q.dir = 1; q.waitUntil = {S}.time.now + 1e9; }})({Q})")
    b.eval(f"{S}.spawnAt({{x: {x - 35}, y: {D8}, route: 'inside'}})")
    wait(1.5)                       # (a line's own second of grace after she is hers again)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.eval(f"(q => {{ const p = q.people[0], img = {S}.add.image(p.x - 6, {D8} - 30, 'tangerine'); "
           f"q.people[0].bag = {{ t0: {S}.time.now, img, x0: img.x, y0: img.y }}; }})({Q})")
    wait(after)
    inbag = b.eval(f"!{LADY}.bag?.img")
    b.key("right", True)
    t0, hit = b.now(), None
    while b.now() - t0 < 2.5:
        b.advance(1 / 60)
        hit = b.eval(f"{S}.lastMishap?.id ?? null")
        if hit or b.eval(f"{S}.player.x") > x + 40:
            break
    b.key("right", False)
    return inbag, hit, round(b.eval(f"{S}.player.x") - x)


def main():
    b = pt.Browser(stepped=True)
    try:
        for after in (0.0, 0.2, 0.5, 0.8):
            inbag, hit, past = run(b, after)
            print(f"run at her {after} s after the hit (fruit in the bag: {inbag}): {hit or 'no hit'}, {past} px past her middle")
        print("errors:", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
