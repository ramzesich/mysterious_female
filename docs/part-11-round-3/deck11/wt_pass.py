"""Does anyone hold her between the cafe's aft end and the Great Outdoors, deck 11, before region 8? Real keys, walking only (no jump, no dash; E where a door stops her), both ways.
    python docs/part-11-round-3/deck11/wt_pass.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

S = "window.__ship"
F = floor_y(11)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=buffet", start=None)
    b.wait(1.0)
    for a, z, key in ((195.5, 211.0, "right"), (211.0, 195.5, "left")):
        b.eval(f"{S}.spawnAt({{x: {X(a)}, y: {F}, route: 'inside'}})")
        b.wait(0.8)
        b.key(key, True)
        t, last, slow = 0, None, []
        while t < 15:
            b.wait(0.1)
            t += 0.1
            x, mode, hit = b.eval(f"[{S}.player.x, {S}.mode, {S}.lastMishap?.name ?? null]")
            m = x / 48 - 10
            if last is not None and abs(m - last) < 0.1:
                if not slow or slow[-1] != round(m, 1):
                    slow.append(round(m, 1))
                b.tap("e")
                b.wait(0.2)
                t += 0.2
            last = m
            if (m >= z) if key == "right" else (m <= z):
                break
        b.key(key, False)
        b.wait(0.3)
        print(key, "from", a, "to", round(last, 1), "in", round(t, 1), "s; slowed at", slow, "; hit", hit)
    print("regions", b.eval(f"{S}.progress.save.regions"), "errors:", b.eval("window.__errors || []"))
finally:
    b.close()
