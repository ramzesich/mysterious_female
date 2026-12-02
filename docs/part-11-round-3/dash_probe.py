"""How the people who bounce her answer her dash (the user, 2026-12-02: "How do all the NPC's that bounce and eat
tangerines react to the dash currently?"): for every line that bounces her (`QUEUES` with `bounce`) and the paper rounds'
stewards (`Skimmer`), she runs at the first of them from each side and presses D at two distances: 150 px (her cry
reaches them, 4.5 m) and 300 px (it does not; the dash carries her into them). What came of it.
    python docs/part-11-round-3/dash_probe.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402

S = "window.__ship"
LIST = f"""{S}.world.movers.map((m, i) => [i, m.constructor.name, m.def?.id, !!m.def?.bounce,
  (m.people || (m.person ? [m.person] : [])).length]).filter(r => (r[1] === 'Queue' && r[3]) || r[1] === 'Skimmer')"""


def who(i):
    return f"(m => (m.people || [m.person])[0])({S}.world.movers[{i}])"


def run(b, i, side, dist):
    P = who(i)
    info = b.eval(f"(p => p && {{ x: p.x, y: {S}.world.movers[{i}].def.y ?? p.sprite.y, eats: {S}.world.people.canEat?.(p) ?? null }})({P})")
    if not info:
        return None
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.teleport(info["x"] - side * dist, info["y"])
    b.wait(0.4)
    b.eval(f"{S}.lastMishap = null")
    key = "right" if side > 0 else "left"
    b.key(key, True)
    b.advance(0.1)
    b.key("d", True); b.advance(0.05); b.key("d", False)
    closest, passed, aside, held = 9999, False, None, 0
    x0 = None
    for _ in range(100):
        b.advance(1 / 60)
        r = b.eval(f"(p => [{S}.player.x, p.x, !!p.aside, !!p.blocking, {S}.isLunging(), {S}.mode])({P})")
        hx, px, a, bl, lg, mode = r
        x0 = x0 if x0 is not None else px
        d = abs(hx - px)
        if d < closest:
            closest, aside = d, (a, bl, lg)
        if (hx - px) * side > 12:
            passed = True
    b.key(key, False)
    hit = b.eval(f"{S}.lastMishap && {S}.lastMishap.id")
    b.advance(2.5)
    return dict(eats=info["eats"], passed=passed, hit=hit, at_closest_aside_blocking_lunging=aside, closest=round(closest))


def main():
    b = pt.Browser(stepped=True)
    out = {}
    try:
        b.open("?reset&play&cards=all&tangerines=infinite", start=None)
        b.wait(1.0)
        b.eval(f"{S}.save.verbs.includes('dash') || {S}.save.verbs.push('dash')")
        for i, kind, mid, _, n in b.eval(LIST):
            for side in (1, -1):
                for dist in (150, 300):
                    r = run(b, i, side, dist)
                    out[f"{mid} {'aft' if side > 0 else 'fwd'}-going {dist}"] = r
                    print(mid, kind, "going", "aft" if side > 0 else "fwd", dist, r, flush=True)
    finally:
        b.close()
    (pt.OUT / "dash_probe.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
