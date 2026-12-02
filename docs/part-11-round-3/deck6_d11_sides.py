"""The user's D11 (2026-12-02): sounds heard through the ship's side between deck 6's promenade and its inside. She stands
at eight spots along deck 6 on each side 10 s each (1.5 s after each move left out: the camera, still catching up, has
her ears where it is); every sound placed in the world that is heard there is listed by effect and source line.
Before the fix the Library's step stool creaked on the promenade; after it each side hears only its own.

    python docs/part-11-round-3/deck6_d11_sides.py
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import playtest as pt
from playtest import D6, exact_x, wait
S = "window.__ship"
HOOK = r"""(() => { const f = window.__sfx; if (f.__hooked) return; f.__hooked = true; window.__calls = [];
  const at = f.at.bind(f); let pos = null;
  f.at = (x, y) => { pos = { x, y, st: (new Error().stack.split(String.fromCharCode(10))[2] || '').trim() }; return at(x, y); };
  for (const k of Object.keys(f)) { const v = f[k]; if (typeof v !== 'function' || ['at','listen','ambience','hold','render','mute','toggle'].includes(k)) continue;
    f[k] = (...a) => { const P = f.played; P.length = 0; const q = pos; pos = null; const r = v.apply(f, a); if (q) window.__calls.push({ n: k, x: Math.round(q.x), y: Math.round(q.y), st: q.st, heard: P.length > 0 }); return r; }; }
})()"""
b = pt.Browser(stepped=True)
out = {}
try:
    b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
    wait(1.0)
    b.eval(HOOK)
    b.key("left", True); wait(0.1); b.key("left", False)
    for route in ("promenade", "inside"):
        for m in (118, 128, 140, 150, 162, 175, 188, 200):
            b.eval(f"{S}.spawnAt({{x: {exact_x(m)}, y: {D6}, route: '{route}'}}); {S}.safeUntil = 1e12; {S}.scareContact = () => false")
            wait(1.5)
            b.eval('window.__calls = []')
            wait(10)
            calls = b.eval("window.__calls")
            near = [c for c in calls if c["heard"] and abs(c["y"] - D6) < 100 and abs(c["x"] - exact_x(m)) < 700]
            out[f"{route}@{m}"] = near
finally:
    b.close()
for k, v in out.items():
    seen = {}
    for c in v:
        key = (c["n"], c["st"].split("/")[-1].split(")")[0])
        seen.setdefault(key, []).append(round((c["x"] - 480) / 48, 1))
    print(k, {f"{a} {s}": (len(xs), min(xs), max(xs)) for (a, s), xs in seen.items()})
