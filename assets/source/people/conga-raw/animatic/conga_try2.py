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
    b.eval(f"{S}.scareContact = () => false")
    # head-on: wait until the line walks aft (toward her) from the forward end
    for i in range(400):
        b.advance(0.1, draw=False)
        st = b.eval(f"{C}.state_()")
        if st["dir"] > 0 and not st["turn"] and st["x"] < exact_x(58.5): break
    print("line", st, "her", b.eval(f"{S}.player.x"))
    b.key("left", True)
    for i in range(150):
        b.advance(0.1, draw=False)
        frames.append(walk.snap(b).convert("RGB"))
        if i % 10 == 0: print(round(i / 10, 1), b.eval(f"[{S}.mode, Math.round({S}.player.x), {C}.state_().she, Math.round({C}.state_().x), {C}.state_().dir]"))
    b.key("left", False)
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
frames[0].save(OUT / "conga-game2.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
sel = list(range(0, len(frames), 12))
s = Image.new("RGB", (480, 130 * len(sel)))
for k, i in enumerate(sel): s.paste(frames[i].crop((0, 90, 480, 220)), (0, k * 130))
s.resize((960, 260 * len(sel)), Image.NEAREST).save(OUT / "conga-game2-sel.png")
