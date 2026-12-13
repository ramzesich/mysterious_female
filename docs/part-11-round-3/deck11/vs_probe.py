"""The towel war in the game, with real keys, in numbers: a run into each, a sweep of jumps over them both ways, a jump too late
or short, her dash both ways, a tangerine on the towel and at a lady.

    python docs/part-11-round-3/deck11/vs_probe.py [sweep]"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
S = "window.__ship"
F = floor_y(11)
W = f"{S}.world.towelWar"
b = pt.Browser(stepped=True)


def put(x, run=False):
    b.eval(f"(() => {{ const s = {S}; s.lastMishap = null; s.sprung = 0; s.spawnAt({{x: {x}, y: {F}, route: 'inside'}}); }})()")
    b.wait(1.3)


def trace(key, jump_at=None, secs=3.0, way=1, dash_at=None, lob=False):
    """Run with `key` held; jump when her middle is `jump_at` px short of the nearer lady's. What came of it."""
    near = walk.js(b, f"{W}.ladies[{0 if way > 0 else 1}]")
    b.key(key, True)
    t, jumped, out, top = 0, False, [], 0
    while t < secs:
        st = walk.js(b, f"(() => {{ const s = {S}, p = s.player, w = {W}.state(); return [p.x, p.y, s.mode, s.sprung || 0, w.dent, s.lastMishap?.id ?? null, w.flying !== null, s.grounded, w.frame]; }})()")
        x, y, mode, sp, dent, hit, fly, gr, fr = st
        top = max(top, F - y)
        out.append(st)
        if jump_at is not None and not jumped and (near - x) * way <= jump_at:
            b.key("space", True)
            jumped = True
        if dash_at is not None and not jumped and (near - x) * way <= dash_at:
            b.tap("d")
            jumped = True
        if hit:
            break
        b.advance(1 / 60, draw=False)
        t += 1 / 60
    b.key("space", False)
    b.key(key, False)
    return out, top


try:
    b.open("?reset&play&cards=all&tangerines=infinite", start=None)
    b.wait(1.0)
    print(walk.js(b, f"{W}.state()"))
    for way, key, start in ((1, "right", 112.0), (-1, "left", 118.75)):
        put(X(start))
        o, _ = trace(key, way=way, secs=2.0)
        print("run", key, "hit", o[-1][5], "at", round(o[-1][0] / 48 - 10, 2))
        b.wait(4.5)
        print("   back at", round(b.state()["x"] / 48 - 10, 2))
    for way, key, start in ((1, "right", 111.5), (-1, "left", 118.9)):
        for j in ((26, 32, 40, 56, 68, 74) if way > 0 else (66, 60, 48, 36, 32, 28)):
            put(X(start))
            o, top = trace(key, jump_at=j, way=way, secs=3.0)
            sp = [q for q in o if q[3]]
            land = next((q for k, q in enumerate(o) if sp and k > o.index(sp[0]) and (q[7] or q[2] != "play")), None)
            print("jump", key, j, "hit", o[-1][5], "sprung", round(sp[0][3]) if sp else None, "dents", sorted({q[4] for q in o if q[4] is not None}),
                  "top", round(top), "down", land and (round(land[0] / 48 - 10, 2), land[2]), "end", round(o[-1][0] / 48 - 10, 2), o[-1][2])
            if o[-1][5]:
                b.wait(4.5)
    for way, key, start in ((1, "right", 111.5), (-1, "left", 118.7)):
        b.wait(2.0)
        put(X(start))
        o, _ = trace(key, dash_at=70, way=way, secs=1.6)
        print("dash", key, "hit", o[-1][5], "fly frames", sum(q[6] for q in o), "end", round(o[-1][0] / 48 - 10, 2), o[-1][2])
    b.eval(f"window.__log = []")
    for what, m, keys in (("lob", 113.2, ["up"]), ("lob", 112.6, ["up"]), ("lob", 112.0, ["up"]), ("roll", 113.6, [])):
        put(X(m))
        b.hold(["right"], 0.03)
        for k in keys:
            b.key(k, True)
        b.tap("f")
        for k in keys:
            b.key(k, False)
        path, lastv = [], None
        for _ in range(150):
            b.advance(1 / 60, draw=False)
            q = walk.js(b, f"(t => t && [t.img.x, {F} - t.img.y, t.img.body?.velocity.y ?? 0, t.floating])({S}.loose.all.at(-1))")
            if q:
                path.append(q)
        ups = [(round(p[0] / 48 - 10, 2), round(p[1])) for a, p in zip(path, path[1:]) if a[2] > 20 and p[2] < -100]
        print(what, "from", m, "sprang at", ups, "ends", path and (round(path[-1][0] / 48 - 10, 2), round(path[-1][1]), path[-1][3]))
        b.eval(f"[...{S}.loose.all].forEach(t => {S}.loose.remove(t))")
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
