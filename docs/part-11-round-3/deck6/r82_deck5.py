"""Row 82: deck 5's two strollers (N1, `haz_stroll_5`, 93 to 97.5 m until the lunch) are the rail couple, made again on
2026-12-03: the stroll recorded in the running game from the renderer snapshot (her hidden and untouchable), before
and after the new pair goes in.

    python docs/part-11-round-3/deck6/r82_deck5.py before|after|eat-after
Into docs/part-11-round-3/deck6/r82-deck5-<tag>.gif (2x, 10 a second, 10 s), -still.png (2x) and -close.png (4x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def main():
    tag = sys.argv[1]
    a, z = exact_x(93.0), exact_x(97.5)
    mid = (a + z) / 2
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {a - 100}, y: {D5}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(0)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({mid}, {D5 - 60})")
        wait(0.5)
        frames = []
        if tag.startswith("eat"):
            # (A tangerine laid at each one's feet, the game's own: each takes it up and eats it where they stand.)
            b.eval(f"""(() => {{ const q = {S}.world.movers.find(m => m.def && m.def.id === 'haz_stroll_5');
                q.people.forEach(p => {S}.loose.throw(p.x + p.dir * 4, {D5} - 12, 0, 0, false)); }})()""")
        for i in range(100):
            b.advance(0.1, draw=False)
            frames.append(walk.snap(b))
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
        big[0].save(OUT / f"r82-deck5-{tag}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
        big[30].save(OUT / f"r82-deck5-{tag}-still.png")
        sa, sz, fy = a - v[0], z - v[0], D5 - v[1]
        close = frames[30].crop((int(sa - 30), int(fy - 80), int(sz + 30), int(fy + 6)))
        close.resize((close.width * 4, close.height * 4), Image.NEAREST).save(OUT / f"r82-deck5-{tag}-close.png")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
