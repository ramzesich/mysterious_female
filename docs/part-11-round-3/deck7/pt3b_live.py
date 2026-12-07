"""The florist in the running game: her round, her wash, run into head on, at her back, in a jump. Into pt3b-live.png.
python docs/part-11-round-3/deck7/pt3b_live.py"""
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
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_florist_7')"
shots = []


def st(b):
    return json.loads(b.eval(f"JSON.stringify({Q}.state())"))


def shoot(b, what):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    y = int(D7 - 136 - v[1])
    shots.append(img.crop((0, y, 480, y + 144)))
    print(len(shots), what, st(b), b.eval(f"[{S}.player.x, {S}.player.y]"))


def place(b, m, d):
    b.eval(f"(q => {{ const p = q.people[0]; p.x = {X(m)}; p.dir = {d}; q.stage = 'walk'; q.at = {1 if d > 0 else 0}; q.nextAt = 0; q.graceUntil = 0; q.bouncedAt = 0; }})({Q})")


def ready(b):
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {Q}.graceUntil = 0; {Q}.bouncedAt = 0")


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&stay&at=lobby7", start=None)
        wait(1.5)
        shoot(b, "start")
        print("fuss", wait_js(b, f"{Q}.stage === 'fuss'", 12))
        wait(0.6)
        shoot(b, "fuss at the forward urn")
        b.key("right", True)
        wait_js(b, f"{S}.player.x > {X(76.0)}", 3)
        shoot(b, "passing")
        wait_js(b, f"{S}.player.x > {X(78.3)}", 3)
        b.key("right", False)
        print("hit?", b.eval(f"{S}.lastMishap"))
        wait(0.9)
        shoot(b, "shaking her head")
        wait_js(b, f"{Q}.stage === 'take'", 5)
        wait(0.1)
        shoot(b, "take")
        for name, d, jump in (("head on", -1, False), ("at her back", 1, False), ("head on in a jump", -1, True)):
            b.teleport(X(76.2), D7)
            wait(0.3)
            place(b, 78.8, d)
            ready(b)
            b.key("right", True)
            if jump:
                wait_js(b, f"{Q}.people[0].x - {S}.player.x < 90", 3)
                b.key("space", True)
            got = wait_js(b, f"!!{S}.lastMishap", 3)
            shoot(b, name + " hit " + str(got) + str(b.eval(f"{S}.lastMishap?.id")))
            b.key("right", False)
            b.key("space", False)
            for t in (0.4, 0.5, 0.6):
                wait(t)
                shoot(b, name)
            h = b.eval(f"(h => h && [h.x, h.top])({S}.popups.herHead())")
            print("her head", h)
            wait_js(b, f"{S}.mode === 'play' && !{S}.scareFrom", 8)
            wait(0.4)
            print("after", st(b), b.eval(f"[{S}.player.x, {S}.player.y]"))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    o = Image.new("RGB", (968, 148 * -(-len(shots) // 2)), (255, 255, 255))
    for i, im in enumerate(shots):
        o.paste(im, (i % 2 * 484, i // 2 * 148))
    o.resize((o.width * 2, o.height * 2), 0).save(OUT / "pt3b-live.png")


if __name__ == "__main__":
    main()
