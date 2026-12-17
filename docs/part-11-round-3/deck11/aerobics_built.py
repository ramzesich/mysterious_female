"""The studio and its elastic band as built, with real keys: each case's frames tiled (aerobics-built-<case>.png): hop, crawl, caught going aft, going forward, dash, a tangerine."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11); B = f"{S}.world.movers.find(m => m.def?.id === 'haz_band_11')"
b = pt.Browser(stepped=True); st = lambda: b.eval(f"{B}.state()")
def snap(t): i = walk.snap(b).convert("RGB"); d = ImageDraw.Draw(i); d.rectangle((0, 0, 479, 12), fill="black"); d.text((4, 1), t, fill="white"); return i
def tile(name, ims, cols=3, box=(0, 20, 480, 178)):
    w, h = box[2] - box[0], box[3] - box[1]; o = Image.new("RGB", (w * cols, h * -(-len(ims) // cols)))
    for k, i in enumerate(ims): c = i.crop(box); c.paste(i.crop((0, 0, w, 13)), (0, 0)); o.paste(c, (k % cols * w, k // cols * h))
    o.save(HERE / f"aerobics-built-{name}.png")
def until(f, limit=8):
    for _ in range(int(limit / .02)):
        if f(): return True
        b.wait(.02)
    return False
def put(m): b.eval(f"{S}.lastMishap = null"); until(lambda: b.eval(f"{S}.mode === 'play' && !{S}.respawning && !{S}.isSafe()"), 12); b.teleport(pt.exact_x(m), Y); b.wait(1.1)
try:
    b.open("?reset&play&at=salon11&tangerines=infinite&cards=all", start=None); b.wait(1.0); print(st(), b.eval("window.__errors || []"))
    put(66.2); b.tap("right", .05); b.wait(1.2); snap("").save(HERE / "aerobics-built-full.png")
    cases = sys.argv[1:] or ["hop", "crawl", "aft", "fwd", "dash", "fruit"]
    if "hop" in cases:
        put(66.6); until(lambda: st()["t"] > 2900 or st()["t"] < 50); until(lambda: st()["low"] and st()["t"] < 200); ims = []
        b.key("right", True); hop = False
        for k in range(60):
            x = b.eval(f"{S}.player.x")
            if not hop and x > 3764: b.key("space", True); hop = True
            b.wait(.04)
            if k % 5 == 0: ims.append(snap(f"hop {k * .04:.2f} x {x:.0f} {st()['frame']}"))
        b.key("right", False); b.key("space", False); tile("hop", ims); print("hop", b.eval(f"[{S}.player.x, {S}.lastMishap]"))
    if "crawl" in cases:
        put(68.3); until(lambda: st()["low"]); until(lambda: st()["high"]); ims = []
        b.key("down", True); b.wait(.1); b.key("right", True)
        for k in range(50):
            b.wait(.04)
            if k % 5 == 0: ims.append(snap(f"crawl {k * .04:.2f} x {b.eval(f'{S}.player.x'):.0f} {st()['frame']}"))
        b.key("right", False); b.key("down", False); tile("crawl", ims); print("crawl", b.eval(f"[{S}.player.x, {S}.lastMishap]")); b.wait(.5)
    for case, m, key in (("aft", 66.6, "right"), ("fwd", 73.0, "left")):
        if case not in cases: continue
        put(m); b.key(key, True); print(case, "caught", until(lambda: b.eval(f"!!{S}.lastMishap"), 5), b.eval(f"{S}.lastMishap")); b.key(key, False); ims = []
        for k in range(34):
            if k % 2 == 0: g = st()["gag"]; ims.append(snap(f"{case} {k * .06:.2f} {g and [round(g['x']), round(g['y'])]}"))
            b.wait(.06)
        tile(case, ims); b.wait(4); print(case, "back at", b.state()["x"], b.state()["mode"], st()["gag"])
    if "dash" in cases:
        put(67.0); b.eval(f"{S}.save.verbs && 0"); b.key("right", True); until(lambda: b.eval(f"{S}.player.x") > 3752, 3); b.tap("d", .05); ims = []
        for k in range(16): ims.append(snap(f"dash {k * .04:.2f} x {b.eval(f'{S}.player.x'):.0f}")); b.wait(.04)
        b.key("right", False); tile("dash", ims[::2]); print("dash", b.eval(f"[{S}.player.x, {S}.lastMishap]"))
    if "fruit" in cases:
        put(67.7); b.tap("right", .03); b.tap("f", .05); print("eating", until(lambda: st()["eating"], 4)); ims = []
        for k in range(12): ims.append(snap(f"eating {k * .35:.2f}")); b.wait(.35) if k != 3 else (b.key("right", True), b.wait(.35)); b.key("right", False) if k == 8 else None
        tile("fruit", ims); print("past him", b.eval(f"[{S}.player.x, {S}.lastMishap]")); print("done", until(lambda: not st()["eating"], 8), st())
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
