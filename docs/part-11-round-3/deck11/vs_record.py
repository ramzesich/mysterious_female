"""The towel war as it plays: recorded in the running game with real keys, its own clock, 20 pictures a second. Into
docs/part-11-round-3/deck11/vs-play-<n>.gif (2x) and vs-play.png (the key moments, the game's own pixels)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
F = floor_y(11)
W = f"{S}.world.towelWar"
b = pt.Browser(stepped=True)
keys = []


def put(m):
    b.wait(1.6)
    b.eval(f"(() => {{ const s = {S}; s.lastMishap = null; s.spawnAt({{x: {X(m)}, y: {F}, route: 'inside'}}); }})()")
    b.wait(1.2)


def film(name, key, secs, when=None, act=None, want=()):
    """`when(x)`: her place at which `act` is pressed (held to the end if a jump)."""
    frames, did, n = [], False, int(secs * 20)
    got = set()
    if key:
        b.key(key, True)
    for i in range(n):
        x = b.state()["x"]
        if act and not did and (when is None or when(x)):
            if act == "space":
                b.key("space", True)
            elif act == "lob":
                b.key("up", True)
                b.key("f", True)
            else:
                b.key(act, True)
            did = True
        frames.append(walk.snap(b).convert("RGB"))
        st = walk.js(b, f"{W}.state()")
        hit = walk.js(b, f"{S}.lastMishap?.id ?? null")
        for tag, ok in (("dent", st["dent"] == 1), ("fly", st["flying"] is not None and st["pic"] >= 20), ("air", abs(st["sprung"]) > 0 and abs(b.state()["y"] - (F - 62)) < 4), ("end", i == n - 1)):
            if ok and tag in want and tag not in got:
                got.add(tag)
                keys.append(frames[-1])
        b.advance(0.05 - 1 / 60, draw=False)
        if act == "lob" and did:
            b.key("f", False)
            b.key("up", False)
        if hit and key:
            b.key(key, False)
            key = None
    for k in ("space", "d", key):
        if k:
            b.key(k, False)
    big = [f.resize((960, 540), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"vs-play-{name}.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    print(name, len(frames), b.eval("window.__errors || []"))


try:
    b.open("?reset&play&at=towelwar11&cards=all&tangerines=infinite", start=None)
    b.wait(1.0)
    print(b.state()["x"] / 48 - 10)
    L = walk.js(b, f"{W}.ladies")
    put(112.0)
    film("1-bump", "right", 3.4, want=("end",))
    b.wait(2.0)
    put(111.8)
    film("2-spring-aft", "right", 2.6, lambda x: x > L[0] - 48, "space", ("dent", "air"))
    put(118.7)
    film("3-spring-back", "left", 2.4, lambda x: x < L[1] + 46, "space", ("dent", "air"))
    put(111.8)
    film("4-dash", "right", 2.0, lambda x: x > L[0] - 80, "d", ("fly",))
    put(112.4)
    b.hold(["right"], 0.03)
    film("5-tangerine", None, 3.0, None, "lob", ("end",))
finally:
    b.close()
s = Image.new("RGB", (2 * 484, -(-len(keys) // 2) * 190), (20, 20, 28))
for i, k in enumerate(keys):
    s.paste(k.crop((0, 60, 480, 246)), (i % 2 * 484, i // 2 * 190))
s.save(OUT / "vs-play.png")
