"""Row 78, met from afar (2026-12-06): she runs aft from 125 m (the walkway's ladder) at the tarp from six moments of
its own round; caught or not, each. Prints the list.

    python docs/part-11-round-3/deck7/r78_far.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import D7, MS, exact_x as X, wait, wait_js, hold_until  # noqa: E402

T = f"{MS}.world.movers.find(m => m.def?.id === 'haz_tarp_7')"


def main():
    b = pt.Browser(stepped=True)
    got = []
    try:
        for k in range(8):
            b.open("?reset&play&at=tarp7")
            wait(0.4)
            b.teleport(X(125.0), D7, "promenade")
            wait(0.6 * k + 0.3)
            left = b.eval(f"{T}.def.left")
            hold_until(b, ["right"], lambda st: b.eval(f"{T}.state") == "gag" or st["x"] > left + 90, 8)
            got.append(b.eval(f"{T}.state") == "gag")
        print("caught:", got, "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
