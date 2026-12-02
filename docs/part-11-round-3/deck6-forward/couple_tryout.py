"""Deck 6's couple at the atrium's rail made obstacles, two placements tried in the running game (the Design session,
2026-12-02; reads the game, writes nothing in the repo), as docs/part-11-round-3/deck6_standing.py tried them where they
stand (44 px apart: a wall):

  together   24 px apart, one hop over the two (`over` 30, `reach` 4), as Restaurant Reservations' pair on deck 5
  apart      3 m apart, each a standing person of their own: two hops, a landing between them

Run from the repo:  python docs/part-11-round-3/deck6-forward/couple_tryout.py"""
import sys
import pathlib

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "docs" / "part-11-round-3"))
import playtest as pt           # noqa: E402
import walk                     # noqa: E402
import deck6_standing as D      # noqa: E402
from playtest import D6, wait   # noqa: E402

S, W = D.S, D.W
ORIG = ["amb_couple_6_her", "amb_couple_6_him"]


def place(b, defs):
    b.eval(f"""(() => {{ const w = {W}, Q = w.movers.find(m => m.def && m.def.id === 'haz_gallery').constructor;
        {' '.join(f"w.people.byId[{o!r}].gone = true;" for o in ORIG)}
        for (const d of {defs}) w.movers.push(new Q(w, d));
        w.people.refresh(); }})()""")
    wait(0.2)


b = pt.Browser(stepped=True)
try:
    # --- together: one hop over the two
    D.fresh(b)
    x = b.eval(f"{W}.people.byId['amb_couple_6_her'].sprite.x")
    place(b, f"[{{ id: 'try_pair', x: {x}, x0: {x}, x1: {x} + 34, y: {D6}, v: 0, who: ['atriumwoman', 'railman'], stand: true, gaps: [0, 24], "
             f"faces: [1, -1], bounce: true, over: 30, reach: 4 }}]")
    mid = (x + 12 - 480) / 48
    print(f"=== together: 24 px apart at {(x - 480) / 48:.2f} and {(x + 24 - 480) / 48:.2f} m, one hop at their middle ({mid:.2f} m), hands free")
    walk.sweep(b, 6, mid, lo=20, hi=84, step=4)
    # --- apart: two hops
    D.fresh(b)
    x1, x2 = x, x + 144
    place(b, f"[{{ id: 'try_a', x: {x1}, x0: {x1}, x1: {x1} + 10, y: {D6}, v: 0, who: ['atriumwoman'], stand: true, gaps: [0], bounce: true, face: 1 }}, "
             f"{{ id: 'try_b', x: {x2}, x0: {x2}, x1: {x2} + 10, y: {D6}, v: 0, who: ['railman'], stand: true, gaps: [0], bounce: true, face: -1 }}]")
    for side, name in ((-1, "going aft"), (1, "going forward")):
        p, q = (x1, x2) if side < 0 else (x2, x1)
        print(f"=== apart: 3 m apart at {(x1 - 480) / 48:.2f} and {(x2 - 480) / 48:.2f} m, two hops, {name}")
        D.pair_table(b, p, q, side)
    if b.errors:
        print("errors:", b.errors[-3:])
finally:
    b.close()
