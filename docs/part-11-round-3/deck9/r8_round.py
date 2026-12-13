"""Item 8 (P), the couple's round with her (45; the user's preview r8-pull.gif, 2026-12-13) recorded in the running game,
stepped by hand, from the renderer at the game's px: run into head on (r8-round-head.gif), caught up with from behind
(r8-round-behind.gif), jumped into (r8-round-jump.gif); a strip of each.

    python docs/part-11-round-3/deck9/r8_round.py"""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
WZ = f"{W}.movers.find(m => m.def?.id === 'haz_waltz_9')"
D9 = floor_y(9)


def record(b, name, n, step=0.1, box=(90, 60, 390, 215)):
    frames, states = [], []
    cx = b.eval(f"{WZ}.people[0].x")
    for _ in range(n):
        b.eval(f"(c => {{ c.stopFollow(); c.centerOn({cx}, {D9 - 60}); }})({S}.cameras.main)")
        b.advance(step, draw=False)
        frames.append(walk.snap(b).crop(box))
        states.append(b.eval(f"[{WZ}.state().round, {S}.mode, {S}.lastMishap?.id]"))
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
    big[0].save(OUT / f"r8-round-{name}.gif", save_all=True, append_images=big[1:], duration=round(step * 1000), loop=0)
    keys = frames[2:: max(1, len(frames) // 10)][:10]
    strip = Image.new("RGB", (len(keys) * keys[0].width, keys[0].height))
    for i, f in enumerate(keys):
        strip.paste(f, (i * f.width, 0))
    strip.resize((strip.width * 2, strip.height * 2), Image.NEAREST).save(OUT / f"r8-round-{name}.png")
    return states


def setup(b, x, dir):
    b.open("?reset&play&at=waltz9&cards=all", start=None)
    b.wait(0.8)
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'glide'; q.walked = 0; q.dir = {dir}; p.x = {x}; }})({WZ})")


b = pt.Browser(stepped=True)
try:
    mid = round(X(37))
    # Head on: they glide forward (left), she runs aft (right) into them.
    setup(b, mid, -1)
    b.teleport(mid - 110, D9)
    b.wait(0.2)
    b.eval(f"{S}.safeUntil = 0")
    b.key("right", True)
    st = record(b, "head", 50)
    b.key("right", False)
    print("head", [s for s in st if s[0]][:1], st[-1])
    # From behind: they glide aft (right), she catches them up running aft.
    setup(b, mid, 1)
    b.teleport(mid - 110, D9)
    b.wait(0.2)
    b.eval(f"{S}.safeUntil = 0")
    b.key("right", True)
    st = record(b, "behind", 50)
    b.key("right", False)
    print("behind", [s for s in st if s[0]][:1], st[-1])
    # A jump into them, head on.
    setup(b, mid, -1)
    b.teleport(mid - 120, D9)
    b.wait(0.2)
    b.eval(f"{S}.safeUntil = 0")
    b.key("right", True)
    b.advance(0.25, draw=False)
    b.key("space", True)
    st = record(b, "jump", 50)
    b.key("space", False)
    b.key("right", False)
    print("jump", [s for s in st if s[0]][:1], st[-1])
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
