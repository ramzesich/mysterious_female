"""Row 82, the couple at deck 6's atrium rail, in the running game (2026-12-03), from the renderer snapshot:
  pass   she stands aft of them while they talk; as they turn out to us she walks forward behind them, and on; then
         they turn back to each other
  bump   she walks into them while they talk: the bounce (10f)
  eat    a tangerine rolled to their feet while they talk

    python docs/part-11-round-3/deck6/r82_play.py pass|bump|eat
Into docs/part-11-round-3/deck6/r82-play-<case>.gif (2x, 10 a second); their state printed every 0.5 s.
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
Q = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_couple_6')"


def state(b):
    return b.eval(f"(q => [!!q.out, q.people.map(p => [Math.round(p.x), !!p.blocking, p.washBy ?? 0, p.sprite.frame.name, +p.sprite.depth.toFixed(2)]),"
                  f" Math.round({S}.player.x), {S}.mode, {S}.lastMishap ?? ''])({Q})")


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "pass"
    x = exact_x(84.3)
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x + 90}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"{S}.player.setFlipX(true); {S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x + 10}, {D6 - 50})")
        walking = done = False
        secs = {"pass": 16, "bump": 8, "eat": 12}[case]
        # (The bump and the tangerine start as a talk begins: from turned out to talking.)
        if case != "pass":
            for _ in range(200):
                was = state(b)[0]
                b.advance(0.05, draw=False)
                if was and not state(b)[0]:
                    break
        for i in range(secs * 10):
            st = state(b)
            if case == "pass" and st[0] and not walking and not done:
                b.key("left", True)
                walking = True
            if walking and st[2] < x - 50:
                b.key("left", False)
                walking, done = False, True
            if case == "bump" and i == 5:
                b.key("left", True)
            if case == "bump" and st[3] != "play":
                b.key("left", False)
            if case == "eat" and i == 3:
                b.eval(f"{S}.loose.throw({x + 40}, {D6} - 8, -90, 0, false)")
            b.advance(0.1, draw=False)
            frames.append(walk.snap(b))
            if i % 5 == 0:
                print(round(i / 10, 1), st)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"r82-play-{case}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)


if __name__ == "__main__":
    main()
