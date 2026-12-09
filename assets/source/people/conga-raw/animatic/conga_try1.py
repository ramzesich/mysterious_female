import sys
from pathlib import Path
ROOT = Path("C:/Users/ramze/Development/mysterious_female-fill-ship")
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image
import playtest as pt, walk
from build_ship_map import exact_x
OUT = Path("C:/Users/ramze/AppData/Local/Temp/deck8")
S = "window.__ship"
C = f"{S}.world.movers.find(m => m.constructor.name === 'Conga')"
b = pt.Browser(stepped=True)
frames = []
try:
    b.open("?play&at=party8", start=None)
    pt.wait(1.5); b.advance(0.5, draw=False)
    print("errors", b.eval("window.__errors || []"))
    print("conga", b.eval(f"(c => c && c.state_())({C})"))
    def shot():
        img = walk.snap(b).convert("RGB")
        frames.append(img)
    # wait until the line walks forward (dir -1) and its tail is ahead of her
    b.eval(f"{S}.scareContact = () => false")
    for i in range(140):
        b.advance(0.1, draw=False)
        st = b.eval(f"{C}.state_()")
        if st["dir"] < 0 and not st["turn"] and st["x"] < exact_x(62): break
    print("line", b.eval(f"{C}.state_()"), "her", b.eval(f"{S}.player.x"))
    b.key("left", True)
    for i in range(110):
        b.advance(0.1, draw=False)
        shot()
        if i % 10 == 0: print(round(i / 10, 1), b.eval(f"[{S}.mode, Math.round({S}.player.x), {C}.state_().she]"))
    b.key("left", False)
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
frames[0].save(OUT / "conga-game1.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
strip = Image.new("RGB", (480, 270 * 6))
for k, i in enumerate(range(0, len(frames), len(frames) // 6)[:6]): strip.paste(frames[i], (0, k * 270))
strip.save(OUT / "conga-game1-strip.png")
