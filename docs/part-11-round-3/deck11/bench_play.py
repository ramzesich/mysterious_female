"""The sauna's benches played from the link with real keys: to the massage table, E, she goes in and sits, Bumbusik's massage, she comes back: bench-play.png"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"; G, M = f"{S}.world.people.byId.amb_massage_guest", f"{S}.world.people.byId.amb_masseur"
b = pt.Browser(stepped=True); pics = []
x = lambda: b.state()["x"] / 48 - 10
key = lambda: b.eval(f"{G}.sprite.anims.currentAnim?.key")
shot = lambda: pics.append(walk.snap(b).convert("RGB").resize((960, 540), 0))
try:
    b.open("?play&at=steam11", start=None); b.wait(0.5); print("start", round(x(), 2)); shot()
    b.key("left", True); b.wait(1.2); print("at the door", round(x(), 2)); b.tap("e")
    n = 0
    while x() > 45.5 and n < 100: b.wait(0.05); n += 1
    b.key("left", False); b.wait(0.4); print("at her table", round(x(), 2), b.eval(f"{S}.lastMishap")); n = 0
    while not b.eval(f"{M}.behind") and n < 60: b.wait(0.5); n += 1
    b.tap("e"); n = 0; seen = []
    while n < 900:
        b.wait(0.1); n += 1; k = key()
        if not seen or seen[-1] != k:
            seen.append(k)
            if k and k.endswith("-sit"): b.wait(1.6); shot()
        if k and k.endswith("-lie"): break
    shot(); print(seen, round(x(), 2), b.state()["mode"], "errors", b.eval("window.__errors || []"))
finally:
    b.close()
o = Image.new("RGB", (964 * len(pics), 540)); [o.paste(p, (964 * k, 0)) for k, p in enumerate(pics)]; o.save(OUT / "bench-play.png")
