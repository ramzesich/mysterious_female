"""Item 8 (P), the cadets at her dash (the user, 2026-12-13): they stay in their doors; a plane met head on goes back to its
thrower, one met from behind flies on. Recorded in the running game with real keys (r8-back-*.gif, a strip of each), then a
sweep of meetings along the lane in numbers.

    python docs/part-11-round-3/deck9/r8_sendback.py [sweep]"""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
PL = f"{W}.movers.find(m => m.def?.id === 'haz_planes_9')"
D9 = floor_y(9)


def setup(b, turn, x, key):
    """She at x facing `key`; the next throw is `turn`'s, at once."""
    b.open("?reset&play&at=cadets9&cards=all&tangerines=infinite", start=None)
    b.wait(0.8)
    b.eval(f"(q => {{ q.planes.forEach(pl => pl.img.destroy()); q.planes = []; q.phase = 'wait'; q.k = -1e9; q.turn = {turn}; }})({PL})")
    b.teleport(x, D9)
    b.tap(key, 0.03)
    b.wait(0.3)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {PL}.k = 1e9")


def plane(b):
    return b.eval(f"(p => p ? {{ ...p }} : null)({PL}.state().planes[0])")


def run(b, turn, x, key, when, film=None):
    """Her dash pressed once the plane is `when` (a test on its place); returns what became of it."""
    setup(b, turn, x, key)
    doors = b.eval(f"{PL}.state().doors")
    frames, dashed, log, after = [], False, [], 0
    b.key(key, False)
    for _ in range(110):
        b.advance(0.05 if film else 1 / 60 * 2, draw=False)
        p = plane(b)
        her = b.eval(f"{S}.player.x")
        if film:
            b.eval(f"(c => {{ c.stopFollow(); c.centerOn({(doors[0] + doors[1]) / 2 + 14}, {D9 - 60}); }})({S}.cameras.main)")
            frames.append(walk.snap(b).crop((30, 60, 450, 215)))
        if p:
            log.append((round(p["x"]), round(D9 - p["y"]), p["dir"], p["back"], p["passed"], round(her)))
            if not dashed and when(p, her):
                b.tap("d", 0.02)
                dashed = True
        elif dashed:
            after += 1
            if after > 6:
                break
    hit = b.eval(f"{S}.lastMishap && {S}.lastMishap.id")
    if film:
        big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
        big[0].save(OUT / f"r8-back-{film}.gif", save_all=True, append_images=big[1:], duration=60, loop=0)
        i0 = next((i for i, e in enumerate(log) if e[3] or e[4]), 0) + len(frames) - len(log) - after
        keys = [frames[i] for i in range(max(0, i0 - 3), min(len(frames), i0 + 30), 4)][:8]
        sheet = Image.new("RGB", (2 * keys[0].width, (len(keys) + 1) // 2 * keys[0].height))
        for i, f in enumerate(keys):
            sheet.paste(f, (i % 2 * f.width, i // 2 * f.height))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / f"r8-back-{film}.png")
    return doors, log, hit


b = pt.Browser(stepped=True)
try:
    doors = None
    cases = [("his", 0, X(50.5), "left", lambda p, h: h - p["x"] < 150), ("hers", 1, X(46.5), "right", lambda p, h: p["x"] - h < 150),
             ("behind", 0, X(44.5), "right", lambda p, h: p["x"] - h > 70)]
    if "sweep" not in sys.argv:
        for name, turn, x, key, when in cases:
            doors, log, hit = run(b, turn, x, key, when, film=name)
            print(name, "doors", doors, "hit", hit)
            print("  ", log[::3])
    else:
        for turn, key in ((0, "left"), (1, "right")):
            for m in (45.3, 46, 47, 48, 49, 50, 51, 51.6):
                for gap in (40, 110):
                    doors, log, hit = run(b, turn, X(m), key, lambda p, h: abs(h - p["x"]) < gap)
                    back = [e for e in log if e[3]]
                    print(turn, m, gap, "hit", hit, "met", back[0][:2] if back else None, "top", max((e[1] for e in back), default=None),
                          "ends", log[-1][:2] if log else None)
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
