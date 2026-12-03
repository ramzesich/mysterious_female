"""Row 83, the cafe's technician in the running game (2026-12-03), from the renderer's snapshot, 10 frames a second:
  watch  his whole round, she elsewhere
  head   she stands in his way as he glides aft at her (9a)
  back   she stands facing forward as he glides aft into her back (9e)
  into   she runs aft into him as he glides away from her (9d)
  pass   she walks past him while he types at his desk (washed, out of her way)
  hop    she hops over him as he glides at her

    python docs/part-11-round-3/deck6/r83_play.py watch|head|back|into|pass|hop
Into docs/part-11-round-3/deck6/r83-play-<case>.gif (2x); his leg and her state printed.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_tech_6')"
BOX = (3540, 1186, 3980, 1286)


def state(b):
    return b.eval(f"(m => [m.p.leg, Math.round(m.p.cx), !!m.p.blocking, Math.round({S}.player.x), Math.round({S}.player.y), {S}.mode, {S}.lastMishap ?? '', +(((window.__ship.time.now / 1000) % m.round)).toFixed(2)])({M})")


def snap(b):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1])))


def wait_leg(b, leg, limit=20):
    for _ in range(int(limit / 0.05)):
        if state(b)[0] == leg:
            return
        b.advance(0.05, draw=False)


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "watch"
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        # (She waits out of his way until the leg the case starts from, then is put where it needs her.)
        b.eval(f"{S}.spawnAt({{x: 2400, y: {D6}, route: 'inside'}})")
        wait(1.0)
        if case == "watch":
            b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.viewOverride = 6; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D6 - 65}); }})()")
        secs = {"watch": 11, "head": 6, "back": 6, "into": 5, "pass": 5, "hop": 5}[case]
        if case in ("head", "back", "hop", "pass"):
            wait_leg(b, "type")
            x = {"head": 3800, "back": 3800, "hop": 3840, "pass": 3700}[case]
            b.eval(f"{S}.spawnAt({{x: {x}, y: {D6}, route: 'inside'}})")
            b.advance(0.3, draw=False)
            b.eval(f"{S}.player.setFlipX({'false' if case == 'back' else 'true'})")
        if case == "into":
            # (He is faster than her run in the glide: she catches him as he eases to a stop, following him forward.)
            wait_leg(b, "glideBack")
            b.eval(f"{S}.spawnAt({{x: {state(b)[1] + 50}, y: {D6}, route: 'inside'}})")
            b.advance(0.05, draw=False)
            b.advance(0.05, draw=False)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D6 - 65}); }})()")
        held = None
        for i in range(secs * 10):
            st = state(b)
            if case == "into" and i == 0:
                b.key("left", True); held = "left"
            if case == "pass" and i == 1:
                b.key("left", True); held = "left"
            if case == "hop" and st[0] == "glide" and st[1] > 3700 and abs(st[3] - st[1]) < 60 and not held:
                b.key("space", True); held = "space"
            if held and st[5] != "play":
                b.key(held, False); held = None
            b.advance(0.1, draw=False)
            frames.append(snap(b))
            if i % 5 == 0:
                print(round(i / 10, 1), st)
        if held:
            b.key(held, False)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [f.resize((w * 2, h * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"r83-play-{case}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)


if __name__ == "__main__":
    main()
