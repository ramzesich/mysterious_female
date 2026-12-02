"""Row 81, the Viking, in the running game (2026-12-02): his round recorded from the renderer's snapshot (her hidden and
untouchable), his state every tenth of a second, and the page's errors; then a tangerine thrown at him in the air and one
rolled at his feet.

    python docs/part-11-round-3/deck6/r81_play.py [round|catch|chop]
Into docs/part-11-round-3/deck6/r81-play-<case>.gif (2x) and its states printed.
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


def state(b):
    return b.eval(f"(v => {{ const p = v.people[0]; return [p.state, Math.round(p.x), p.dir, p.clip, p.k, !!p.blocking, v.fruit ? 1 : 0]; }})({V})")


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "round"
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        hx = exact_x(98.2)
        her_at = {"round": hx - 260, "catch": exact_x(102.2), "chop": exact_x(102.2)}[case]
        b.eval(f"{S}.spawnAt({{x: {her_at}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        if case == "round":
            b.eval(f"{S}.scareContact = () => false; {S}.player.setAlpha(0)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({hx}, {D6 - 60})")
        frames, secs = [], {"round": 22, "catch": 9, "chop": 12}[case]
        thrown = False
        for i in range(int(secs * 10)):
            b.advance(0.1, draw=False)
            st = state(b)
            if case == "catch" and not thrown and st[0] == "walk" and st[2] > 0 and st[1] > exact_x(97.6):
                # (She faces him and throws, level, as F does: the game's own throw.)
                b.eval(f"{S}.player.setFlipX(true); {S}.loose.throw({S}.player.x - 10, {S}.player.y - 36, -260, -40, false)")
                thrown = True
            if case == "chop" and not thrown and st[0] == "walk" and st[2] > 0 and st[1] > exact_x(96.6):
                b.eval(f"{S}.loose.throw({S}.player.x - 10, {S}.player.y - 6, -110, 0, false)")
                thrown = True
            if i % 1 == 0:
                img = walk.snap(b)
                frames.append(img.resize((960, 540), Image.NEAREST))
            print(round(i / 10, 1), st)
        errs = b.eval("window.__errors || []")
        print("errors:", errs)
        frames[0].save(OUT / f"r81-play-{case}.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    finally:
        b.close()


if __name__ == "__main__":
    main()
