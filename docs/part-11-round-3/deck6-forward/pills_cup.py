"""The pills past the rolling cup in the theatre's aisle (deck 6, 221 to 224.5 m), as built on main a045d669 (the Design
session, 2026-12-02; reads the game, writes nothing in the repo). `loads.pills` failed once in six-at-a-time: hit 25b at
221.7 m. Here: the same walk from the foyer with the pills, the cup's phase set, under two ways of meeting it:

  as the test does   a hop the moment the cup is within 40 px ahead of her, whichever way it rolls
  as it comes        she stops short of its lane and sets off only when it is coming at her, then the same hop

Run from the repo:  python docs/part-11-round-3/deck6-forward/pills_cup.py"""
import math
import sys
import pathlib

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt                         # noqa: E402
from playtest import exact_x, floor_y, wait  # noqa: E402

S = "window.__ship"
W = f"{S}.world"
CUP = f"{W}.movers.find(m => m.def && m.def.id === 'haz_cup_6')"
POP = f"{W}.movers.find(m => m.popcorn)"
POP2 = f"{W}.movers.find(m => m.def && m.def.id === 'haz_popcorn2')"
USHER = f"{W}.movers.find(m => m.def && m.def.id === 'haz_usher_6')"


def setup(b, phase):
    b.open("?reset&play", start=None)
    b.eval("(P => { ['bb1', 'lunch', 'bb_lift', 'bb2', 'riv_prom', 'glimpse1', 'bb3'].forEach(f => P.setFlag(f));"
           " P.open('cards', 'deck'); [2, 3].forEach(r => P.open('regions', r)); })(window.__ship.progress)")
    b.eval(f"{S}.cats.filter(c => ['bb1', 'bb2', 'bb3'].includes(c.flag)).forEach(c => {{ c.gone = true; c.away = true; c.sprite.setVisible(false); }})")
    b.eval(f"{W}.refresh()")
    wait(0.3)
    b.teleport(exact_x(214.0), floor_y(6))
    wait(0.4)
    b.eval(f"if (!{W}.carry) {W}.carryBox.take('pills')")
    wait(0.2)
    # the cup's phase set as she is where she starts her run at it; the usher held at her aft stop, her back turned
    b.eval(f"(c => {{ c.phase = {phase}; }})({CUP})")
    b.eval(f"{S}.lastMishap = null")


def run(b, phase, as_it_comes):
    setup(b, phase)
    key = "right"
    hopped, t_end, jump_until = False, pt.now() + 40, 0.0
    waited = 0.0
    b.key(key, True)
    try:
        while pt.now() < t_end:
            wait(1 / 30)
            s = pt.her(b)
            if s["hit"]:
                return f"HIT {s['hit']} at {s['m']} m"
            if s["carry"] != "pills":
                return f"spilled at {s['m']} m"
            if s["m"] >= 225.4:
                return "past it, the pills in her hands" + (f" (waited {waited:.1f} s)" if waited else "")
            cx, ph = b.eval(f"(c => [c.x, c.phase])({CUP})")
            coming = math.sin(ph) < 0          # (its speed is half * w * sin(phase): toward the bow, at her, when negative)
            if jump_until and pt.now() >= jump_until:
                b.key("space", False)
                jump_until = 0.0
            if as_it_comes and not hopped and s["x"] >= exact_x(219.8) and not (coming and cx - s["x"] < 150):
                b.key(key, False)               # she stands short of its lane until it is coming at her and near
                waited += 1 / 30
                continue
            b.key(key, True)
            gap = cx - s["x"]
            if not hopped and 0 < gap < 40 and s["down"]:
                b.key("space", True)
                jump_until, hopped = pt.now() + 0.3, True
        return f"time at {pt.her(b)['m']} m"
    finally:
        b.key(key, False)
        b.key("space", False)


b = pt.Browser(stepped=True)
try:
    for as_it_comes in (False, True):
        print("--- " + ("as it comes: she waits short of its lane until it rolls at her" if as_it_comes else "as the test does: a hop whichever way it rolls"))
        good = 0
        for k in range(12):
            phase = k * math.pi / 6
            r = run(b, phase, as_it_comes)
            good += r.startswith("past")
            print(f"   the cup's phase {k * 30:3d} deg at her start: {r}")
        print(f"   {good} of 12")
    if b.errors:
        print("errors:", b.errors[-3:])
finally:
    b.close()
