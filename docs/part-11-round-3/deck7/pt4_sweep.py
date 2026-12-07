"""How the walk plays: thirty runs through with real keys, never jumping, and thirty hopping what is seen (the bulge or its
trembling, or the fitter, close ahead). Not `?stay`: a hit goes to her checkpoint."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt
from playtest import D7, exact_x as X, wait, wait_js
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fitter_7')"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=carpet7", start=None)
    wait(1)
    for policy in ("run", "hop", "stand"):
        out = {}
        for i in range(24 if policy != "stand" else 6):
            right = i % 2 == 0
            b.eval(f"{Q}.hitAt = 1e12; {Q}.bouncedAt = 1e12")
            wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom && !{S}.isSafe()", 10)
            b.teleport(X(84.6 if right else 97.2), D7)
            wait(0.5 + (i * 0.37) % 3)
            b.eval(f"{Q}.hitAt = 0; {Q}.bouncedAt = 0; {Q}.graceUntil = 0; {S}.lastMishap = null; {S}.safeUntil = 0")
            if policy == "stand":
                b.teleport(X(91.6), D7)
                got = wait_js(b, f"!!{S}.lastMishap", 25)
                k = b.eval(f"{S}.lastMishap?.id") if got else "none in 25 s"
                out[k] = out.get(k, 0) + 1
                continue
            key, d = ("right", 1) if right else ("left", -1)
            b.key(key, True)
            t = 0
            jumping = 0
            while t < 6:
                wait(1 / 30); t += 1 / 30
                r = json.loads(b.eval(f"JSON.stringify((() => {{ const q = {Q}, h = {S}.player; return {{ x: h.x, m: {S}.lastMishap?.id ?? null, p: q.people[0].x, b: q.b, pb: q.people[0].blocking, g: {S}.grounded, w: {S}.lastMishap?.what }} }})())"))
                if r["m"] or (right and r["x"] > X(96.6)) or (not right and r["x"] < X(85.4)): break
                if policy == "hop":
                    if jumping and t - jumping > 0.4: b.key("space", False); jumping = 0
                    near = lambda x, lo, hi: lo < (x - r["x"]) * d < hi
                    danger = (r["b"]["at"] in ("up", "tremble") and near(r["b"]["x"], 10, 50)) or near(r["p"], 10, 56)
                    if danger and r["g"] and not jumping: b.key("space", True); jumping = t
            b.key(key, False); b.key("space", False)
            k = f"{r['m']}:{r['w']}" if r["m"] else "through"
            out[k] = out.get(k, 0) + 1
        print(policy, out)
finally:
    b.close()
