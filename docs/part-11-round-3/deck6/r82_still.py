"""Row 82, the couple at deck 6's atrium rail made obstacles (2026-12-03): today (they stand 44 px apart facing us,
behind her) and the plan's way (face to face 24 px apart, in her way, one hop over the two, as deck 5's
Restaurant Reservations pair), the game's full view from the renderer snapshot, she standing aft of them for scale.

    python docs/part-11-round-3/deck6/r82_still.py
Into docs/part-11-round-3/deck6/r82-still.png (today above, the plan below, 2x) and r82-still-close.png (4x).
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
W = f"{S}.world"
ORIG = ["amb_couple_6_her", "amb_couple_6_him"]


def shot(b, cx, her_x):
    b.eval(f"{S}.spawnAt({{x: {her_x}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
    wait(1.5)
    b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setFlipX(true)")
    b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({cx}, {D6 - 60})")
    wait(0.3)
    b.advance(1 / 60, draw=True)
    b.advance(1 / 60, draw=True)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return walk.snap(b).convert("RGB"), v


def main():
    x = exact_x(84.3)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        today, v = shot(b, x + 20, x + 90)
        b.eval(f"""(() => {{ const w = {W}, Q = w.movers.find(m => m.def && m.def.id === 'haz_gallery').constructor;
            {' '.join(f"w.people.byId[{o!r}].gone = true; w.people.byId[{o!r}].sprite.setVisible(false);" for o in ORIG)}
            w.movers.push(new Q(w, {{ id: 'try_pair', x: {x}, x0: {x}, x1: {x} + 24, y: {D6}, v: 0, who: ['atriumwoman', 'railman'],
                stand: true, gaps: [0, 24], faces: [1, -1], bounce: true, over: 30, reach: 4 }}));
            w.people.refresh(); }})()""")
        wait(0.5)
        plan, _ = shot(b, x + 20, x + 90)
        both = Image.new("RGB", (today.width, today.height * 2 + 4), (255, 255, 255))
        both.paste(today, (0, 0))
        both.paste(plan, (0, today.height + 4))
        both.resize((both.width * 2, both.height * 2), Image.NEAREST).save(OUT / "r82-still.png")
        sx, fy = x - v[0], D6 - v[1]
        box = (int(sx - 70), int(fy - 90), int(sx + 140), int(fy + 6))
        a, c = today.crop(box), plan.crop(box)
        close = Image.new("RGB", (a.width * 2 + 4, a.height), (255, 255, 255))
        close.paste(a, (0, 0))
        close.paste(c, (a.width + 4, 0))
        close.resize((close.width * 4, close.height * 4), Image.NEAREST).save(OUT / "r82-still-close.png")
        print("x", x, "view", v, "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
