"""The fitter and his bulge in the running game: his round, popping under her standing, running, run into, hopped. Into
pt4-live.png.    python docs/part-11-round-3/deck7/pt4_live.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X, wait, wait_js  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fitter_7')"
shots = []


def st(b):
    return json.loads(b.eval(f"JSON.stringify({Q}.state())"))


def shoot(b, what):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    y = int(D7 - 136 - v[1])
    shots.append(img.crop((0, y, 480, y + 144)))
    print(len(shots), what, st(b), b.eval(f"[Math.round({S}.player.x), {S}.player.y]"))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&stay&at=carpet7", start=None)
        wait(1.2)
        shoot(b, "start")
        for want in ("stomp", "scratch", "walk"):
            print(want, wait_js(b, f"{Q}.stage === '{want}'", 12))
            wait(0.55)
            shoot(b, want)
        # Under her standing.
        for name, run in (("standing", 0), ("running", 1)):
            b.eval(f"{Q}.hitAt = 1e12")
            b.teleport(X(92.4), D7)
            wait(0.5)
            b.eval(f"(q => {{ q.hitAt = 0; q.people[0].x = {X(87.4)}; q.stage = 'walk'; q.b = {{ at: 'run', x: {X(88.0)}, to: {X(92.4)} + {40 if run else 0}, t0: {S}.time.now }}; {S}.lastMishap = null; {S}.safeUntil = 0; }})({Q})")
            if run:
                wait_js(b, f"{Q}.b.at === 'tremble'", 4)
                wait(0.12)
                b.key("right", True)
            got = wait_js(b, f"!!{S}.lastMishap", 4)
            b.key("right", False)
            shoot(b, f"{name} {got} {b.eval(f'{S}.lastMishap?.id')}")
            for t in (0.25, 0.25, 0.4, 0.9):
                wait(t)
                shoot(b, name)
            print("head", b.eval(f"(h => h && [h.x, h.top])({S}.popups.herHead())"))
            wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom", 8)
            wait(0.3)
            print("after", st(b), b.eval(f"[{S}.player.x, {S}.player.y]"))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    o = Image.new("RGB", (968, 148 * -(-len(shots) // 2)), (255, 255, 255))
    for i, im in enumerate(shots):
        o.paste(im, (i % 2 * 484, i // 2 * 148))
    o.resize((o.width * 2, o.height * 2), 0).save(OUT / "pt4-live.png")


if __name__ == "__main__":
    main()
