"""Deck 8's two new people in the running game (the user, 2026-12-10): KL the steward polishing the handrail
(`haz_polisher_8`, 140.45 to 142.75 m) and KO the gent filming the atrium (`haz_filmer_8`, 97.6 to 100.4 m). Their hops swept
(each held still where he is), run into with no hop both ways (the bounce, 10f), her dash through each (passable, his
reaction), and a tangerine at each (the steward eats it, the gent films it).

    python docs/part-11-round-3/deck8_two_checks.py [hop] [bump] [dash] [fruit]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import wait  # noqa: E402
from build_ship_map import FLOOR_ROW, TILE, x_of  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
D8 = FLOOR_ROW[8] * TILE
WHO = {"haz_polisher_8": 141.5, "haz_filmer_8": 99.0}


def mv(mid):
    return f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"


def fresh(b, link="?reset&play&at=party8"):
    b.open(link, start=None)
    wait(1.0)


def freeze(b, mid, m):
    """Held still at m, standing in her way (the hop's own sweep, as the lady with the bags')."""
    b.eval(f"""(q => {{ const p = q.people[0]; p.x = {x_of(m)}; q.world.people.place(p);
        q.browse = (dt, time) => {{ p.blocking = true; p.moving = 0; q.set(p.meta.stand); q.hold(p, time); }}; }})({mv(mid)})""")
    wait(0.1)


def bump(b, mid, side):
    """She runs at him from 2 m off on `side` (-1 forward of him), no hop: the gag she gets."""
    m = WHO[mid]
    freeze(b, mid, m)
    b.wait_for(f"{S}.mode === 'play'", timeout=20)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.eval(f"{S}.spawnAt({{x: {x_of(m) + side * 96}, y: {D8}, route: 'inside'}})")
    wait(1.2)
    key = "right" if side < 0 else "left"
    b.key(key, True)
    t0 = pt.now()
    while pt.now() - t0 < 3 and not b.eval(f"{S}.lastMishap"):
        wait(0.05)
    b.key(key, False)
    return b.eval(f"{S}.lastMishap && ({S}.lastMishap.name || {S}.lastMishap.id || JSON.stringify({S}.lastMishap))")


def main():
    what = sys.argv[1:] or ["hop", "bump", "dash", "fruit"]
    b = pt.Browser(stepped=True)
    try:
        if "hop" in what:
            for mid, m in WHO.items():
                fresh(b)
                freeze(b, mid, m)
                print(f"=== {mid}: a hop over him, held still at {m} m, hands free")
                walk.sweep(b, 8, m, lo=12, hi=76, step=8)
        if "bump" in what:
            for mid in WHO:
                fresh(b)
                for side in (-1, 1):
                    got = bump(b, mid, side)
                    print(f"=== {mid}: run into from {'forward' if side < 0 else 'aft'}, no hop: {got}")
                    b.wait_for(f"{S}.mode === 'play'", timeout=20)
        if "dash" in what:
            for mid, m in WHO.items():
                fresh(b, "?reset&play&at=party8&cards=all&tangerines=infinite")
                # (At him where he is: he works his way along, not at a set metre. Facing forward on his round he is
                # met from aft, going forward.)
                x = b.eval(f"{mv(mid)}.people[0].x")
                b.eval(f"{S}.spawnAt({{x: {x - 150}, y: {D8}, route: 'inside'}})")
                wait(1.2)
                b.eval(f"{S}.lastMishap = null")
                b.key("right", True)
                t0 = pt.now()
                while pt.now() - t0 < 3 and b.eval(f"{S}.player.x") < b.eval(f"{mv(mid)}.people[0].x") - 70:
                    wait(0.03)
                m = (b.eval(f"{mv(mid)}.people[0].x") - 480) / 48
                b.key("d", True); wait(0.1); b.key("d", False)
                seen = set()
                t0 = pt.now()
                while pt.now() - t0 < 1.6:
                    st = b.eval(f"{mv(mid)}.state()")
                    seen.add(st["stage"] + ("/" + st["look"] if st.get("look") and st["stage"] == "look" else ""))
                    wait(0.05)
                b.key("right", False)
                print(f"=== {mid}: her dash through him: past {b.eval(f'{S}.player.x') > x_of(m) + 20}, hit {b.eval(f'{S}.lastMishap')}, his stages {sorted(seen)}")
        if "fruit" in what:
            for mid, m in WHO.items():
                fresh(b)
                b.eval(f"{S}.spawnAt({{x: {x_of(m) - 200}, y: {D8}, route: 'inside'}})")
                wait(1.0)
                x = b.eval(f"{mv(mid)}.people[0].x")
                b.eval(f"{S}.loose.throw({x + (30 if mid == 'haz_filmer_8' else 8)}, {D8 - 20}, 0, 0, false)")
                seen = set()
                t0 = pt.now()
                while pt.now() - t0 < 6:
                    st = b.eval(f"{mv(mid)}.state()")
                    seen.add((st["stage"], st.get("eating"), st.get("look") if st["stage"] == "look" else None))
                    wait(0.1)
                print(f"=== {mid}: a tangerine by him: {sorted(seen, key=str)}")
        print("errors:", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
