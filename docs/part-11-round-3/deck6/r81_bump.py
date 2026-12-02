"""Row 81, the Viking: she runs into his front while he marches at her (his shield up as she bounces, 10f, her
checkpoint), and into his back (the bounce alone), in the running game (2026-12-02). States printed; r81-bump.gif.

    python docs/part-11-round-3/deck6/r81_bump.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
V = f"{S}.world.movers.find(m => m.def && m.def.viking)"

b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
    wait(1.0)
    frames = []
    for case in ("front", "back"):
        # (He walks aft from 97.5 m; she comes at his front from aft, or runs after him from forward.)
        b.eval(f"(v => {{ const p = v.people[0]; Object.assign(p, {{ state: 'walk', dir: 1, x: {exact_x(97.5)}, walked: 0, t0: {S}.time.now }}); }})({V})")
        her = exact_x(101.0) if case == "front" else exact_x(96.2)
        b.eval(f"{S}.spawnAt({{x: {her}, y: {D6}, route: 'inside'}})")
        wait(0.3 if case == "front" else 1.2)
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({exact_x(98.0)}, {D6 - 60})")
        key = "left" if case == "front" else "right"
        b.key(key, True)
        for i in range(30):
            b.advance(0.05, draw=False)
            st = b.eval(f"(v => {{ const p = v.people[0]; return [p.state, p.clip, p.k, {S}.mode, Math.round({S}.player.x - p.x)]; }})({V})")
            if i % 2 == 0:
                frames.append(walk.snap(b).resize((960, 540), Image.NEAREST))
            print(case, round(i * 0.05, 2), st)
            if st[0] == "guard" or st[3] != "play":
                break
        b.key(key, False)
        for i in range(12):
            b.advance(0.1, draw=False)
            frames.append(walk.snap(b).resize((960, 540), Image.NEAREST))
            print(case, "after", b.eval(f"(v => {{ const p = v.people[0]; return [p.state, p.clip, p.k, {S}.mode, {S}.lastMishap]; }})({V})"))
        wait(4.0)
    print("errors:", b.eval("window.__errors || []"))
    frames[0].save(OUT / "r81-bump.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
finally:
    b.close()
