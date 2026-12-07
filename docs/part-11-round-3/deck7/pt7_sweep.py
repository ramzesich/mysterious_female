"""The VR girl hopped, real keys: take-offs from 30 to 90 px short of her, at each moment of her round, both ways. Prints which clear."""
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
from playtest import D7, exact_x as X, wait_js
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_vrgirl_7')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&stay&at=arcade7", start=None)
    pt.wait(1)
    for stage, ms in (("walk", 600), ("swing", 0), ("swing", 400), ("swing", 750)):
        for way, key in ((1, "right"), (-1, "left")):
            row = []
            for off in range(30, 81, 10):
                b.eval(f"{Q}.hitAt = 1e12")
                wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{S}.isSafe()", 12)
                gx = X(192.05)
                b.eval(f"(q => {{ const p = q.people[0]; p.x = {gx} - 10; q.way = {-way}; q.fit(); q.go('puff', {S}.time.now); }})({Q})")
                b.teleport(gx - way * (200 if way > 0 else 92), D7)
                pt.wait(0.1)
                b.key(key, True)
                wait_js(b, f"({S}.player.x - {gx}) * {way} > {-off - 12}", 3)
                # (the girl in her moment, standing in for her round)
                b.eval(f"(q => {{ const p = q.people[0]; p.x = {gx}; q.way = {-way}; q.base = {gx}; q.rounds = 3; q.stage = '{stage}'; q.t0 = {S}.time.now - {ms}; q.base = {gx} - q.way * ({ms} / 1000 * 18 * 2.1) * ('{stage}' === 'walk'); q.hitAt = 0; q.graceUntil = 0; {S}.lastMishap = null; }})({Q})")
                wait_js(b, f"({S}.player.x - {gx}) * {way} > {-off}", 2)
                b.key("space", True)
                over = wait_js(b, f"({S}.player.x - {gx}) * {way} > 70 || !!{S}.lastMishap", 2)
                b.key("space", False)
                b.key(key, False)
                row.append((off, b.eval(f"!{S}.lastMishap") and b.eval(f"({S}.player.x - {gx}) * {way} > 60")))
            print(stage, ms, key, " ".join(f"{o}:{'ok' if c else '--'}" for o, c in row))
finally:
    b.close()
