"""The two links given for the play, walked exactly as given with real keys: caf-link-cafe11.png, caf-link-washie11.png (the first screen of each) and what she met.
    python docs/part-11-round-3/deck11/caf_links.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
K = f"{S}.world.movers.find(m => m.def?.id === 'npc_washie')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=cafe11", start=None)
    b.wait(1.5)
    walk.snap(b).resize((960, 540), 0).save(OUT / "caf-link-cafe11.png")
    b.key("right", True)
    t, met = 0, None
    while t < 45 and met is None:
        st = b.eval(f"(() => {{ const s = {S}, q = s.world.movers.find(m => m.def?.id === 'haz_queue').state(); return [s.player.x, s.mode, q.filter(p => p.blocking).map(p => p.x - s.player.x).filter(d => d > 0 && d < 60).length, s.lastMishap?.name ?? null]; }})()")
        if st[2] and st[1] == "play":
            b.key("space", True)
            b.wait(0.3)
            b.key("space", False)
            t += 0.3
        b.wait(0.1)
        t += 0.1
        if b.eval(f"{K}.now().state") == "scene":
            met = round(t, 1)
    b.key("right", False)
    b.wait_for(f"{S}.mode === 'play'", timeout=6)
    print("cafe11: met him after", met, "s; hit by", st[3], "; the flag", b.eval(f"{S}.world.progress.has('washie')"))
    b.open("?play&at=washie11&tangerines=infinite&did=bb1,washie", start=None)
    b.wait(1.0)
    walk.snap(b).resize((960, 540), 0).save(OUT / "caf-link-washie11.png")
    b.tap("f")
    b.wait(1.6)
    print("washie11: F at once:", b.eval(f"{K}.now()"))
    b.wait(2)
    b.key("right", True)
    b.wait(0.4)
    b.tap("d")
    b.wait(0.2)
    b.key("right", False)
    print("D:", b.eval(f"{K}.now()"))
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
