"""The salon and the man under the hood dryer played in the game with real keys, from the start link: sz-play-1-in.gif (in by the glass door, past him, a sneeze),
sz-play-2-hit.gif (back at him into the slices, her checkpoint), sz-play.png; the ship from outside.    python docs/part-11-round-3/deck11/sz_play.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S, X, F = "window.__ship", pt.exact_x, pt.floor_y(11)
K = f"{S}.world.movers.find(m => m.constructor.name === 'Sneezer')"
b = pt.Browser(stepped=True)
st = lambda: b.eval(f"{K}.state()")
x = lambda: b.state()["x"] / 48 - 10
pics = []


def go(sec, dt=0.06):
    for _ in range(round(sec / dt)):
        b.advance(dt, draw=False); pics.append(walk.snap(b).convert("RGB"))


def save(name):
    global pics
    big = [p.crop((0, 60, 480, 215)).resize((960, 310), 0) for p in pics]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=60, loop=0)
    r, pics = pics, []
    return r


def until(t):
    n = 0
    while not t <= st()["t"] < t + 100 and n < 900:
        go(0.06); n += 1


try:
    b.open("?play&at=salon11&did=bb1&tangerines=infinite", start=None); b.wait(0.6)
    print("start", round(x(), 2), b.eval(f"{S}.save.tangerines"))
    go(0.5); b.key("left", True); go(1.0); print("at the door", round(x(), 2)); b.tap("e"); go(0.35); b.key("left", False)
    door = len(pics) - 1
    go(0.3); print("in the doorway", round(x(), 2)); until(600); b.key("left", True)
    while x() > 60.6: go(0.06)
    b.key("left", False); until(-1100); a = save("sz-play-1-in")
    until(-560); b.key("right", True)
    n = 0
    while b.state()["mode"] == "play" and n < 40: go(0.06); n += 1
    b.key("right", False); hit = len(pics) - 1; go(4.6); print("hit", b.eval(f"{S}.lastMishap"), "now", round(x(), 2), b.state()["mode"])
    c = save("sz-play-2-hit")
    sheet = Image.new("RGB", (964 * 2, 544 * 3))
    for k, p in enumerate((a[door + 3], a[door + 12], a[-2], c[hit + 1], c[hit + 8], c[hit + 24])):
        sheet.paste(p.resize((960, 540), 0), (k % 2 * 964, k // 2 * 544))
    sheet.save(OUT / "sz-play.png")
    b.teleport(X(61.5), F); b.wait(0.6); b.tap("o"); b.wait(1.5); walk.snap(b).convert("RGB").resize((960, 540), 0).save(OUT / "sz-outside.png"); print("outside seen")
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
