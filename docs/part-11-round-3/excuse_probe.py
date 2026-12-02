"""With a load (the lunch), how the people who bounce her answer "Excuse me!!!" (D with a load: the cry, no dash; the
user, 2026-12-02): for each line that bounces her and the paper stewards, she stands 150 px (in the cry's reach) or 300 px
(out of it) from the first of them and calls; then walks at them. Whether they turned at the call, how long, and
whether she passed.    python docs/part-11-round-3/excuse_probe.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from dash_probe import LIST, S  # noqa: E402


def who(i):
    return (f"(m => m.p ? {{ get x() {{ return m.x; }}, get aside() {{ return !m.p.blocking; }}, sprite: m.p.sprite, "
            f"get stopped() {{ return m.until > {S}.time.now; }} }} : m.people[0])({S}.world.movers[{i}])")


def run(b, i, side, dist):
    P = who(i)
    info = b.eval(f"(p => p && {{ x: p.x, y: {S}.world.movers[{i}].def.y }})({P})")
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.teleport(info["x"] - side * dist, info["y"])
    b.wait(0.3)
    b.eval(f"if (!{S}.world.carry) {S}.world.carryBox.take('lunch')")
    b.wait(0.6)
    b.eval(f"{S}.player.setFlipX({str(side < 0).lower()})")
    b.key("d", True); b.advance(0.05); b.key("d", False)
    b.advance(0.2)
    turned = b.eval(f"!!{P}.aside")
    key = "right" if side > 0 else "left"
    b.key(key, True)
    passed, t, first_back = False, 0, None
    for k in range(240):
        b.advance(1 / 60)
        hx, px, a = b.eval(f"(p => [{S}.player.x, p.x, !!p.aside])({P})")
        if abs(hx - px) < 62 and first_back is None:
            first_back = a
        if (hx - px) * side > 20:
            passed, t = True, round(k / 60, 2)
            break
    b.key(key, False)
    hit = b.eval(f"{S}.lastMishap && {S}.lastMishap.id")
    load = b.eval(f"!!{S}.world.carry")
    b.advance(1.5)
    return dict(turned_at_call=turned, back_turned_within_62px=first_back, passed=passed, in_s=t, hit=hit, load_kept=load)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all&tangerines=infinite", start=None)
        b.wait(1.0)
        b.eval(f"{S}.save.verbs.includes('dash') || {S}.save.verbs.push('dash')")
        for i, kind, mid, _, n in b.eval(LIST):
            for side in (1, -1):
                for dist in (150, 300):
                    print(mid, "aft" if side > 0 else "fwd", dist, run(b, i, side, dist), flush=True)
    finally:
        b.close()


if __name__ == "__main__":
    main()
