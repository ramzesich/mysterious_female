"""Row 32 in the running game (2026-12-07): Magnum's sitters and waiter from `?play&at=cork7`, walked by real keys: the
room (r32-live-room.png, the game's whole view), the hit head on and the hit from behind, recorded a frame each 70 ms
(r32-live-front.gif, r32-live-behind.gif, and eight moments of each, r32-live-front.png, -behind.png).

    python docs/part-11-round-3/deck7/r32_live.py"""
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
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_cocktails_7')"
P = f"{Q}.people[0]"


def record(b, name, key, start_m, him_m, him_dir):
    """Him set walking at `him_m` the way `him_dir` goes, she running at him from `start_m`."""
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {Q}.graceUntil = 0")
    b.teleport(X(start_m), D7)
    pt.wait(1.3)
    k = 0 if him_dir < 0 else 1
    b.eval(f"(p => {{ p.x = {X(him_m)}; p.lookUntil = 0; p.waitUntil = 0; p.k = {k}; p.goal = p.plan[{k}].x; p.dir = {him_dir}; }})({P})")
    b.key(key, True)
    fr, after = [], 0
    for i in range(80):
        b.advance(0.07, draw=False)
        fr.append(walk.snap(b))
        if b.eval(f"!!{Q}.gag") or after:
            if not after:
                b.key(key, False)
                hit = i
            after += 1
        if after > 36:
            break
    b.key(key, False)
    print(name, "frames", len(fr), "hit at", hit if after else None, b.eval(f"JSON.stringify([{S}.lastMishap, {Q}.state()])"))
    fr = fr[max(0, hit - 8):]
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in fr]
    big[0].save(OUT / f"r32-live-{name}.gif", save_all=True, append_images=big[1:], duration=70, loop=0)
    h0 = min(8, hit)
    picks = [h0 - 2, h0, h0 + 2, h0 + 4, h0 + 7, h0 + 8, h0 + 11, h0 + 22]
    w, h = 240, 135
    sh = Image.new("RGB", (4 * (w * 2 + 6), 2 * (h * 2 + 6)), (255, 255, 255))
    for i, n in enumerate(picks):
        f = fr[min(n, len(fr) - 1)]
        c = f.crop((120, 90, 360, 225))
        sh.paste(c.resize((w * 2, h * 2), Image.NEAREST), ((i % 4) * (w * 2 + 6), (i // 4) * (h * 2 + 6)))
    sh.save(OUT / f"r32-live-{name}.png")


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=cork7", start=None)
        pt.wait(1.5)
        b.teleport(X(123.2), D7)
        pt.wait(1.2)
        pt.wait_js(b, f"{P}.lookUntil > {S}.time.now + 1200 && {P}.x > {X(124)}", 20)
        a = walk.snap(b)
        a.resize((a.width * 3, a.height * 3), Image.NEAREST).save(OUT / "r32-live-room.png")
        record(b, "front", "left", 125.2, 122.2, 1)
        pt.wait(4)
        record(b, "behind", "right", 120.6, 122.0, 1)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
