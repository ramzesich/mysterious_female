"""Jumps on the floors today's proposal fills, where nothing of their own deck can hit her: does anything of ANOTHER deck
hit her there? (The Design session, 2026-12-02; reads the game, writes nothing in the repo.) Found by a sweep over deck
6's robot: scenario 27, the tag of deck 7's kids, on deck 6 at about 42 m. Each floor: a jump on the spot every half
metre, twice over (things on a round move).

Run from the repo:  python docs/part-11-round-3/deck6-forward/jump_probe.py"""
import sys
import pathlib

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt                         # noqa: E402
from playtest import exact_x, floor_y, wait  # noqa: E402

S = "window.__ship"
FLOORS = [
    (6, 24.0, 117.0, "?reset&play&did=bb1,lunch,bb_lift", "deck 6 forward of the fog"),
    (7, 82.5, 116.5, "?reset&play&did=bb1,lunch,bb_lift,bb2", "deck 7, the atrium and Magnum's"),
    (7, 203.0, 243.0, "?reset&play&did=bb1,lunch,bb_lift,bb2", "deck 7, the Stardust balcony (before near-catch 3)"),
    (9, 27.0, 53.0, "?reset&play&did=bb1,lunch,bb_lift,bb2,bb3", "deck 9, the officers' corridor"),
]


def jump_at(b, deck, m):
    fy = floor_y(deck)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.flinchUntil = 0")
    b.eval(f"{S}.spawnAt({{x: {exact_x(m)}, y: {fy}, route: 'inside'}})")
    wait(0.25)
    b.eval(f"{S}.lastMishap = null")
    b.key("space", True)
    hit = None
    for i in range(80):
        if i == 27:
            b.key("space", False)
        b.advance(1 / 60)
        hit = b.eval(f"{S}.lastMishap ? ({S}.lastMishap.id ?? {S}.lastMishap.name ?? JSON.stringify({S}.lastMishap).slice(0, 80)) : null")
        if hit:
            break
    b.key("space", False)
    if hit:
        # let the gag and the respawn run out before the next jump
        end = pt.now() + 12
        while pt.now() < end and b.eval(f"{S}.mode") != "play":
            wait(0.2)
        wait(2.4)
    return hit


b = pt.Browser(stepped=True)
try:
    for deck, m0, m1, link, name in FLOORS:
        b.open(link, start=None)
        wait(1.0)
        b.eval("window.__noRespawnGrace = true")
        found = {}
        n = 0
        for rnd in range(2):
            m = m0 + 0.25 * rnd
            while m <= m1:
                h = jump_at(b, deck, m)
                n += 1
                if h:
                    found.setdefault(str(h), []).append(round(m, 1))
                m += 0.5
        print(f"{name}: {n} jumps; " + ("nothing hit her" if not found else "; ".join(f"HIT {k} at {v} m" for k, v in found.items())))
    if b.errors:
        print("errors:", b.errors[-3:])
finally:
    b.close()
