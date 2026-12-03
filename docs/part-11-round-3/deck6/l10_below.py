"""Row L10 (2026-12-03): jumps on deck 5 under deck 6's new checkpoint (72.86 m) must not light it: a jump straight up
every 8 px from 71.5 to 74.5 m on deck 5, the lamp read after each.

    python docs/part-11-round-3/deck6/l10_below.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import D5, exact_x, wait  # noqa: E402

S = "window.__ship"


def main():
    b = pt.Browser(stepped=True)
    lit = n = 0
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.scareContact = () => false")
        for x in range(exact_x(71.5), exact_x(74.5), 8):
            b.eval(f"{S}.spawnAt({{x: {x}, y: {D5}, route: 'inside'}})")
            wait(0.6)
            b.key("space", True)
            wait(0.15)
            b.key("space", False)
            wait(1.0)
            n += 1
            lit += b.eval(f"{S}.save.lastCheckpoint === 'cp_6_cafe'")
        print(n, "jumps on deck 5, lit:", lit, "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
