"""The horn's scene, its sun deck part, with the rival, his card and the new sunbather at their places (2026-12-17): a sheet, a frame every 0.15 s, and a GIF."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw
out = Path(__file__).with_name("horn-again")
b = pt.Browser(stepped=True); frames = []
S = "window.__ship"
try:
    b.open("?reset&play&at=funnel&did=engineer", start=None); b.wait(0.8)
    b.eval(f"(w => {{ w.def.swoop = 1000; w.nextAt = Infinity; }})({S}.world.story.funnelWind)")
    top = walk.js(b, f"{S}.world.data.funnel.y"); cord = walk.js(b, f"{S}.world.story.cordAt.x")
    b.teleport(cord + 6, top); b.wait(0.4); b.tap("e")
    v = walk.js(b, f"{S}.world.data.topdeck.lady.viewX")
    t = 0
    while t < 9:
        b.wait(0.05); t += 0.05
        c = walk.js(b, f"{S}.cameras.main.worldView.centerX")
        if abs(c - v) < 60 and walk.js(b, f"{S}.mode") == "scripted": frames.append((round(t, 2), walk.snap(b)))
    for _ in range(200):
        if walk.js(b, f"{S}.mode") == "play": break
        b.wait(0.1)
    print("flag horn:", walk.js(b, f"{S}.world.story.world.progress?.flagSet?.('horn') ?? {S}.progress.flagSet('horn')"), b.errors[-2:])
    b.teleport(exact_x(134.2), floor_y(12)); b.wait(2.5); after = walk.snap(b)
finally:
    b.close()
print(len(frames), frames[0][0], frames[-1][0])
pick = frames[::3]
crop = lambda i: i.crop((0, 80, 480, 190))
cols = 3; rows = -(-(len(pick) + 1) // cols)
o = Image.new("RGB", (cols * 484, rows * 114)); d = ImageDraw.Draw(o)
for n, (t, i) in enumerate(pick + [("after", after)]):
    x, y = n % cols * 484, n // cols * 114
    o.paste(crop(i), (x, y)); d.text((x + 4, y + 2), f"{t}", fill=(200, 0, 0))
o.save(f"{out}.png")
g = [i.resize((960, 540), Image.NEAREST) for _, i in frames]
g[0].save(f"{out}.gif", save_all=True, append_images=g[1:], duration=50, loop=0)
