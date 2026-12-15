"""The salon with the wrong colour played in the game from its link: in by the glass door, past the sneezing man, beside the two for a whole round; a dash and a tangerine
past them. st-play.gif (the round), st-play.png    python docs/part-11-round-3/deck11/st_play.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S, X, F = "window.__ship", pt.exact_x, pt.floor_y(11)
K = f"{S}.world.movers.find(m => m.constructor.name === 'WrongColour')"
Z = f"{S}.world.movers.find(m => m.constructor.name === 'Sneezer')"
b = pt.Browser(stepped=True)
x = lambda: b.state()["x"] / 48 - 10
try:
    b.open("?play&at=salon11&did=bb1&tangerines=infinite", start=None); b.wait(0.6)
    b.key("left", True); b.wait(1.0); b.tap("e"); b.wait(0.35); b.key("left", False); b.wait(0.3)
    n = 0
    while not 600 <= b.eval(f"{Z}.state().t") < 700 and n < 900: b.advance(1 / 60, draw=False); n += 1
    b.key("left", True)
    while x() > 59.0: b.advance(1 / 30, draw=False)
    b.key("left", False); b.wait(0.8); print("beside them", round(x(), 2), b.eval(f"{S}.lastMishap"))
    v0 = walk.snap(b).convert("RGB"); v0.resize((960, 540), 0).save(OUT / "st-play-view.png")
    n = 0
    while b.eval(f"{K}.state().step") != 0 and n < 2000: b.advance(1 / 60, draw=False); n += 1
    pics, marks = [], []
    for i in range(int(25.2 / .07)):
        b.advance(0.07, draw=False)
        if i % 1 == 0: pics.append(walk.snap(b).convert("RGB").crop((60, 60, 300, 215))); marks.append(b.eval(f"{K}.state()"))
    big = [p.resize((960, 620), 0) for p in pics]; big[0].save(OUT / "st-play.gif", save_all=True, append_images=big[1:], duration=70, loop=0)
    pick = [5, 20, 47, 62, 80, 145, 210, 250, 285, 305, 318, 350]; o = Image.new("RGB", (484 * 4, 314 * 3))
    for k, i in enumerate(pick): o.paste(pics[min(i, len(pics) - 1)].resize((480, 310), 0), (k % 4 * 484, k // 4 * 314))
    o.save(OUT / "st-play.png")
    s0 = b.eval(f"{K}.state().step"); b.key("left", True); b.tap("d"); b.wait(0.7); b.key("left", False); print("dash past", round(x(), 2), b.eval(f"{S}.lastMishap"), s0, b.eval(f"{K}.state().step"))
    b.teleport(X(59), F); b.wait(.3); b.hold("left", .05); b.tap("f"); b.wait(2.0); print("tangerine", b.eval(f"{S}.loose.all.map(t => [t.img.x / 48 - 10, t.resting])"))
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
