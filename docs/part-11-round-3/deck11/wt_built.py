"""The waitress as built, with real keys: what she does over a round and at each thing Bumbusik can do. wt-built.png, wt-built-*.gif.
    python docs/part-11-round-3/deck11/wt_built.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
F = floor_y(11)
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_barwaitress_11')"
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
b = pt.Browser(stepped=True)
shots = []
st = lambda: b.eval(f"{K}.state()")
m = lambda x: round(x / 48 - 10, 2)


def opened(extra="", at=202.9):
    b.open("?reset&play&at=bar11&did=bb5&tangerines=infinite" + extra, start=None)
    b.wait(0.8)
    b.eval(f"{S}.save.verbs.push('dash'); {S}.spawnAt({{x: {X(at)}, y: {F}, route: 'inside'}})")
    b.wait(1.3)


def until(js, limit=20):
    t = 0
    while t < limit and not b.eval(js):
        b.wait(1 / 30); t += 1 / 30
    return t


def shot(t):
    shots.append((t, walk.snap(b)))


def film(name, n, during=None):
    """n pictures, 80 ms apart; `during(k)` before each."""
    pics = []
    for k in range(n):
        if during:
            during(k)
        b.advance(0.08 - 1 / 60, draw=False)
        im = walk.snap(b)
        vx = b.eval(f"{S}.cameras.main.worldView.x")
        pics.append(im.crop((30, 60, 470, 215)).resize((1320, 465), 0))
    pics[0].save(OUT / f"{name}.gif", save_all=True, append_images=pics[1:], duration=80, loop=0)


try:
    opened()
    seen, t0 = [], None
    for k in range(30 * 22):
        b.wait(1 / 30)
        s = st(); key = (s["stage"], s["mugs"], s["goal"])
        if not seen or seen[-1][0] != key:
            seen.append((key, round(k / 30, 1), m(s["x"]), s["blocking"]))
    print("a round (stage, mugs, goal), at s, where, in the way:")
    for q in seen: print("  ", q)
    print("  Bumbusik at", m(b.eval(f"{S}.player.x")), b.eval(f"{S}.lastMishap ?? null"))
    # The dash at her, the mugs in her arms; and from behind.
    for name, mugs, side in (("at her, mugs", True, "front"), ("at her, empty", False, "front"), ("from behind, mugs", True, "behind"), ("from behind, empty", False, "behind")):
        opened()
        until(f"(() => {{ const k = {K}.state(); return k.stage === 'walk' && k.mugs === {'true' if mugs else 'false'} && k.x > {X(204.9)} && k.x < {X(206.4)}; }})()", 25)
        s = st(); way = s["dir"] if side == "front" else -s["dir"]
        b.eval(f"{S}.spawnAt({{x: {s['x'] + way * 62}, y: {F}, route: 'inside'}}, undefined)")
        b.wait(0.05)
        go = "left" if way > 0 else "right"
        b.key(go, True); b.wait(0.1); b.tap("d")
        acts = set()
        for k in range(45):
            b.wait(1 / 30); q = st()
            if q["act"]: acts.add((q["act"]["kind"]))
            if k == 14: shot(f"dash {name}")
        b.key(go, False)
        print("dash", name, "->", acts or "walks on", "; past her:", (b.eval(f"{S}.player.x") - st()["x"]) * way < 0, "; hit", b.eval(f"{S}.lastMishap ?? null"))
    # Run into.
    opened()
    until(f"(() => {{ const k = {K}.state(); return k.stage === 'walk' && k.mugs && k.x < {X(206.6)}; }})()", 25)
    b.key("right", True); until(f"!!{S}.lastMishap", 4); b.key("right", False)
    b.wait(0.7); shot("run into"); print("run into:", b.eval(f"{S}.lastMishap"), st()["struck"])
    b.wait(3.5); print("  after:", st()["struck"], st()["stage"], b.eval(f"{S}.mode"))
    # A hop over her.
    opened()
    until(f"(() => {{ const k = {K}.state(); return k.stage === 'walk' && k.mugs && k.x < {X(206.3)}; }})()", 25)
    b.key("right", True); until(f"{K}.state().x - {S}.player.x < 52", 4); b.key("space", True); b.wait(0.45); b.key("space", False); b.wait(0.6); b.key("right", False)
    print("hop: past her", b.eval(f"{S}.player.x") > st()["x"], "hit", b.eval(f"{S}.lastMishap ?? null"))
    # Passing her at the crate.
    opened(at=206.6)
    until(f"{K}.state().stage === 'hands' && {K}.state().goal === 1", 25); b.key("right", True); b.wait(1.0); b.key("right", False)
    print("at the crate: past her", b.eval(f"{S}.player.x") > st()["x"], "hit", b.eval(f"{S}.lastMishap ?? null"))
    # A tangerine, thrown at her coming.
    for mugs in (True, False):
        opened(at=203.4 if mugs else 208.6)
        until(f"(() => {{ const k = {K}.state(); return k.stage === 'walk' && k.mugs === {'true' if mugs else 'false'} && Math.abs(k.x - {X(205.9)}) < 24; }})()", 25)
        if not mugs: b.tap("left")
        n0 = b.eval(f"{S}.save.tangerines"); b.tap("f")
        log, got = [], False
        def during(k):
            s = st(); a = s["act"]
            if a and (not log or log[-1] != a["k"]): log.append(a["k"])
            if a and a["k"] == 7 and len(log) and log[-1] == 7 and not any(t.startswith("the kick") and str(mugs) in t for t, _ in shots): shot(f"the kick, mugs {mugs}")
        film(f"wt-built-kick{'-mugs' if mugs else ''}", 55, during)
        print("tangerine, mugs", mugs, ": frames", log, "; loose now", b.eval(f"{S}.loose.all.map(t => Math.round((t.img.x / 48 - 10) * 10) / 10)"), "Bumbusik", m(b.eval(f"{S}.player.x")), "count", n0, b.eval(f"{S}.save.tangerines"))
    # Open: behind the counter; nothing of her on the floor.
    opened("&regions=1,2,3,4,5,6,7,8", at=203.2)
    print("open:", st(), b.eval(f"{S}.world.movers.find(m => m.def?.id === 'sportsbar').state()"))
    b.key("right", True); b.wait(1.4); b.key("right", False); shot("open")
    print("  walked through, hit", b.eval(f"{S}.lastMishap ?? null"), m(b.eval(f"{S}.player.x")))
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
out = Image.new("RGB", (2 * 730, ((len(shots) + 1) // 2) * 290), "white")
d = ImageDraw.Draw(out)
for k, (t, im) in enumerate(shots):
    x, y = (k % 2) * 730, (k // 2) * 290
    d.text((x + 6, y + 2), t, font=font, fill="black"); out.paste(im.crop((0, 50, 480, 220)).resize((720, 255), 0), (x, y + 28))
out.save(OUT / "wt-built.png")
