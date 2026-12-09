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
    for i in range(400):
        b.advance(0.1, draw=False)
        st = b.eval(f"{C}.state_()")
        if st["dir"] < 0 and not st["turn"] and exact_x(62.5) < st["x"] < exact_x(64): break
    b.key("left", True)
    rec = False
    for i in range(240):
        b.advance(0.05, draw=False)
        she = b.eval(f"{C}.state_().she")
        if she: rec = True
        if rec:
            img = walk.snap(b).convert("RGB")
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            px = b.eval(f"{S}.player.x") - v[0]; fy = 992 - v[1]
            x0 = int(px - 140)
            frames.append(img.crop((x0, int(fy - 80), x0 + 220, int(fy + 6))).resize((660, 258), Image.NEAREST))
        if rec and she is None and len(frames) > 20: break
    b.key("left", False)
    print("frames", len(frames), "errors", b.eval("window.__errors || []"))
finally:
    b.close()
frames[0].save(OUT / "conga-her-game.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
s = Image.new("RGB", (660, 258 * 4))
for k, i in enumerate([2, 8, 14, 20]): s.paste(frames[min(i, len(frames) - 1)], (0, k * 258))
s.save(OUT / "conga-her-game-strip.png")
