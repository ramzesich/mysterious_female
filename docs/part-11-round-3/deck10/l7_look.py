"""Lamp L7 (deck 10 forward): where a hit by the officer sends her today and with each place for a lamp; each place in the
game's own picture. From the repo's root: python docs/part-11-round-3/deck10/l7_look.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import playtest as pt
from playtest import exact_x, floor_y, hold_until, use_door, stairs_to, wait, wait_js, Browser
from walk import snap

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D = floor_y
m = lambda x: round((x - 480) / 48, 1)
PLACES = {"today": None, "a-crew-door-72": f"{S}.addCheckpoint('mock', {exact_x(72)}, {D(10)}, {{ door: 'door-crew' }})",
          "b-over-glass-door-74": f"{S}.addCheckpoint('mock', {exact_x(74)}, {D(10)}, {{ door: null }})"}

b = Browser(stepped=True)
try:
    for name, add in PLACES.items():
        b.open("?reset&play&at=technical&did=horn,wedding,cake_done&cards=all", start=None)
        wait(0.5)
        b.eval(f"{S}.reachCheckpoint('cp_technical')")
        if add:
            b.eval(add)
        b.teleport(4096 + 24, D(12))
        wait(0.3)
        way = []
        for deck, top in ((11, 4096), (10, 4272)):
            ok = stairs_to(b, deck, at=top)
            assert ok, b.state()
            way.append((deck, m(b.state()["x"]), b.eval(f"{S}.save.lastCheckpoint")))
        print(name, "down the stairs:", way)
        snap(b).save(OUT / f"l7-{name}-1-arrives.png")
        b.teleport(exact_x(74) + 40, D(10))
        wait(0.4)
        use_door(b, 10, 74, 1)
        hold_until(b, "left", lambda st: st["x"] < exact_x(72) - 14, 4)
        wait(0.5)
        print("   through the door:", m(b.state()["x"]), "lamp:", b.eval(f"{S}.save.lastCheckpoint"))
        snap(b).save(OUT / f"l7-{name}-2-lit.png")
        # Into the officer.
        b.eval(f"{S}.lastMishap = null")
        hold_until(b, "left", lambda st: b.eval(f"!!{S}.lastMishap || {S}.respawning"), 12)
        at = m(b.state()["x"])
        wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 14)
        wait(0.6)
        st = b.state()
        print("   hit", b.eval(f"{S}.lastMishap?.id"), "at", at, "-> back at deck", [d for d in range(3, 13) if abs(D(d) - st["y"]) < 6], m(st["x"]))
        snap(b).save(OUT / f"l7-{name}-3-back.png")
finally:
    b.close()
