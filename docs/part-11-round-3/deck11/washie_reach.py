"""From how far a tangerine reaches Washie: a throw, a lob (up held) and a throw in a jump, every 12 px from 24 to 360 px forward of him.
    python docs/part-11-round-3/deck11/washie_reach.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import floor_y  # noqa: E402

S = "window.__ship"
K = f"{S}.world.movers.find(m => m.def?.id === 'npc_washie')"
F, HE = floor_y(11), 9752
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=washie11&tangerines=infinite&did=washie", start=None)
    b.wait(1.0)
    b.eval(f"{S}.progress.learn('throw'); {S}.idleAt = 1e12; 1")
    for how in ("throw", "lob", "jump"):
        got = []
        for d in range(24, 361, 12):
            b.eval(f"{S}.loose.all.slice().forEach(t => {S}.loose.claim(t).destroy()); 1")
            b.teleport(HE - d, F)
            b.eval(f"{S}.player.setFlipX(false); {K}.danced = true; 1")
            b.wait(0.3)
            if how == "lob":
                b.key("up", True)
            if how == "jump":
                b.key("space", True)
                b.wait(0.22)
            b.tap("f")
            b.key("up", False)
            b.key("space", False)
            hit = False
            for _ in range(110):
                b.advance(1 / 30, draw=False)
                if b.eval(f"{K}.now().state") == "wash":
                    hit = True
                    break
            if hit:
                got.append(d)
                for _ in range(200):
                    b.advance(1 / 30, draw=False)
                    if b.eval(f"{K}.now().state") == "sing":
                        break
                b.wait(0.8)
        print(how, "reaches him from", [round(d / 48, 2) for d in got], "m")
finally:
    b.close()
