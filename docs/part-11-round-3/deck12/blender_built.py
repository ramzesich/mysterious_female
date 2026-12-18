"""Los Lobos' bartender in the game, by key: blender-built.png. python blender_built.py [terrace|bistro|dash|fruit|stand ...]"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, hold_until, wait, wait_js, now
from PIL import Image, ImageDraw, ImageFont
BOX = (0, 60, 480, 240); S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18); D12 = pt.D12
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_blender_12')"
m = lambda x: round(x / 48 - 10, 2)
b = pt.Browser(stepped=True); st = lambda: b.eval(f"{Q}.state()")
def sheet(shots, name, cols=4):
    rows = -(-len(shots) // cols); o = Image.new("RGB", (486 * cols, 204 * rows), "white"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(shots): x, y = i % cols * 486, i // cols * 204; d.text((x + 4, y + 1), t, "black", F); o.paste(im.convert("RGB").crop(BOX), (x, y + 22))
    o.save(OUT / name); print(name, len(shots))
def film(secs, step, keys=lambda t: None):
    A, t0 = [], now()
    while now() - t0 < secs: keys(now() - t0); q = st(); A.append((f"{now() - t0:.2f} {q['mode']} {q['stage'] or ''} {m(b.state()['x'])}", walk.snap(b))); wait(step)
    return A
def start(at, x): b.open(f"?reset&play&at={at}&cards=all", start=None); wait(0.6); b.eval(f"{S}.lastMishap = null"); b.teleport(x, D12); wait(0.4)
try:
    for c in sys.argv[1:] or ["terrace"]:
        if c == "terrace":
            start("terrace", 10766); b.tap("e"); wait(0.1); b.key("left", True); low = [False]
            def keys(t):
                x = b.state()["x"] - exact_x(208); want = 112 < x < 178 or low[0] and 106 < x < 178
                if want != low[0]: b.key("left", False); b.key("down", want); low[0] = want; wait(0.03); b.key("left", True)
                if b.eval(f"!!{S}.lastMishap"): b.key("left", False)
            A = film(6.2, 0.12, keys); b.key("left", False); print("hit", b.eval(f"{S}.lastMishap"), "back", m(b.state()["x"]), b.eval(f"{S}.mode")); sheet(A, "blender-built.png", 6)
        if c == "bistro":
            start("bistro", exact_x(204)); b.key("right", True); A = []; t0 = now()
            while now() - t0 < 5 and not b.eval(f"!!{S}.lastMishap"):
                if abs(b.state()["x"] - exact_x(208)) < 24: b.tap("e")
                q = st(); A.append((f"{now() - t0:.2f} {q['mode']} {q['stage'] or ''} {m(b.state()['x'])}", walk.snap(b))); wait(0.1)
            b.key("right", False); print("hit", b.eval(f"{S}.lastMishap"), m(b.state()["x"])); sheet(A, "blender-built-bistro.png", 6)
        if c == "stand":
            start("terrace", exact_x(211.6)); print(st()); t0 = now(); print("burst by itself", wait_js(b, f"{Q}.state().stage === 'wet'", 10), round(now() - t0, 2)); A = film(5.5, 0.3); print("hit", b.eval(f"{S}.lastMishap")); sheet(A, "blender-built-stand.png", 6)
        if c == "dash":
            start("terrace", exact_x(211.9)); b.eval(f"{S}.save.tangerines = 5; {S}.refreshHud(); 1"); b.key("left", True); wait(0.1); b.tap("d"); A = film(2.6, 0.12, lambda t: b.key("left", False) if t > 1.1 else None); print("hit", b.eval(f"{S}.lastMishap")); sheet(A, "blender-built-dash.png", 6)
        if c == "fruit":
            for d, key in ((1.6, "f"), (1.0, "f"), (2.2, "f"), (1.4, "up+f")):
                start("terrace", exact_x(208.5)); b.teleport(10098 + d * 48 if False else exact_x(208) + 70 + d * 48 - (0 if d < 1.3 else 0), D12); b.hold("left", 0.05); b.eval(f"{S}.save.tangerines = 5; {S}.refreshHud(); 1"); wait(0.2)
                if "up" in key: b.key("up", True)
                b.tap("f"); got = wait_js(b, f"{Q}.state().mode === 'serve'", 1.6)
                if "up" in key: b.key("up", False)
                print("thrown from", d, key, got)
                if got and d == 1.6: A = film(4, 0.16); sheet(A, "blender-built-fruit.png", 6); print(st())
    print(b.errors[:3])
finally: b.close()
