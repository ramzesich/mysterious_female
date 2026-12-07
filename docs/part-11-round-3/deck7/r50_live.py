"""Row 50 in the running game, with real keys, stepped (2026-12-07): (a) she runs aft, stops as he shakes, hops the low card,
stands for the high one, runs by; (b) she jumps into a high one; (c) she stands too near his outburst; (d) she runs from
it. Each into r50-live-<case>.gif (the game's own view, 2x) with a log.

    python docs/part-11-round-3/deck7/r50_live.py [cases]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_cards_7')"
C = X(162.4)


class Rec:
    def __init__(self, b, name):
        self.b, self.name, self.fr, self.t, self.log, self.last = b, name, [], 0, [], None

    def step(self, n=1):
        for _ in range(n):
            self.b.advance(0.05 - 1 / 60, draw=False)
            self.fr.append(walk.snap(self.b))
            self.t += 0.05
            st = json.loads(self.b.eval(f"JSON.stringify({Q}.state())"))
            p = self.b.eval(f"(p => [Math.round(p.x), Math.round(p.y), {S}.mode, {S}.lastMishap?.id ?? null, Math.round(p.body.velocity.x)])({S}.player)")
            key = (st["stage"], st["kind"], p[2], p[3], st["n"])
            if key != self.last:
                self.log.append((round(self.t, 2), key, "dx", round(p[0] - C), "dy", p[1] - D7, "lying", st["lying"], st["face"], st["pic"]))
                self.last = key
        return st, p

    def save(self):
        big = [f.resize((960, 540), Image.NEAREST) for f in self.fr]
        big[0].save(OUT / f"r50-live-{self.name}.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
        for q in self.log:
            print(self.name, q)


def kind(b, k):
    b.eval(f"(m => {{ if (m.r) {{ m.r.kind = '{k}'; }} }})({Q})")


def run(b, name):
    b.open("?reset&play&at=chips7", start=None)
    pt.wait(1.0)
    r = Rec(b, name)
    if name == "a":
        b.teleport(X(156.2), D7)
        pt.wait(1.0)
        b.key("right", True)
        for _ in range(60):
            st, p = r.step()
            if st["stage"] == "boil":
                break
        r.step(5)                       # (a quarter of a second to see it)
        b.key("right", False)
        jumped = 0
        for _ in range(200):
            st, p = r.step()
            for kd, x, y in st["air"]:
                if kd == "throw" and y > D7 - 30 and 0 < x - p[0] < 45 and not jumped:
                    b.key("space", True)
                    jumped = 6
            if jumped:
                jumped -= 1
                if jumped == 1:
                    b.key("space", False)
            if st["stage"] == "sigh":
                break
        b.key("right", True)
        r.step(44)
        b.key("right", False)
    elif name == "b":
        b.teleport(X(158.8), D7)
        pt.wait(1.0)
        b.eval(f"{Q}.start({S}.time.now)")
        done = False
        for _ in range(160):
            st, p = r.step()
            if st["stage"] in ("turn", "wind") and st["n"] == 1 and not done:
                kind(b, "high")
            for kd, x, y in st["air"]:
                if kd == "throw" and 0 < x - p[0] < (28 if len(sys.argv) > 2 and sys.argv[2] == "early" else 70) and not done:
                    b.key("space", True)
                    done = True
            if p[3]:
                break
        r.step(90)
        b.key("space", False)
    elif name == "c":
        b.teleport(C - 60, D7)
        pt.wait(1.0)
        b.eval(f"{S}.player.setFlipX(false)")
        b.eval(f"{Q}.start({S}.time.now)")
        r.step(100)
    elif name == "d":
        b.teleport(C + 10, D7)
        pt.wait(1.0)
        b.eval(f"{Q}.start({S}.time.now)")
        r.step(14)
        b.key("right", True)
        r.step(30)
        b.key("right", False)
        r.step(50)
    elif name == "f":                   # her back to him as it bursts
        b.teleport(C + 40, D7)
        pt.wait(1.0)
        b.eval(f"{Q}.start({S}.time.now)")
        r.step(16)
        b.key("right", True)
        r.step(4)
        b.key("right", False)
        r.step(60)
    elif name == "g":                   # from aft, never stopping at the chips, stopping as he shakes; hit by a low card
        b.teleport(X(168.6), D7)
        pt.wait(1.0)
        b.key("left", True)
        for _ in range(80):
            st, p = r.step()
            if st["stage"] == "boil":
                break
        r.step(6)
        b.key("left", False)
        for _ in range(40):
            st, p = r.step()
            if st["n"] == 1:
                kind(b, "low")
                break
        r.step(110)
    elif name == "e":                   # straight through, never stopping
        b.teleport(X(155), D7)
        pt.wait(1.0)
        b.key("right", True)
        r.step(110)
        b.key("right", False)
    print(name, "errors", b.eval("window.__errors || []"))
    r.save()


if __name__ == "__main__":
    for c in ([a for a in sys.argv[1:] if a != "early"] or ["a", "b", "c", "d", "e"]):
        b = pt.Browser(stepped=True)
        try:
            run(b, c)
        finally:
            b.close()
