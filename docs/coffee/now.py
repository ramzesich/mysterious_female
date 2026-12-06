"""The Great Outdoors' coffee station as it is (2026-12-06, the user: "put me there, I want to see how it looks like
using it"): region 8 opened by hand (no link opens a region), she walks to the station with real keys, E; the canvas
exactly (the renderer's snapshot) before, at E and after, every 0.1 s, into docs/coffee/."""
import base64
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402

OUT = Path(__file__).resolve().parent


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


b = pt.Browser(stepped=True)
b.open("?play&at=diner")
b.eval("window.__ship.save.regions.push(8)")
pt.wait(0.5)
src = b.eval("window.__ship.world.things.find(t => t.id === 'src_coffee').x")
pt.hold_until(b, "left", lambda s: s["x"] <= src + 6, 8)
pt.wait(0.4)
frames = [snap(b)]
b.tap("e")
for _ in range(15):
    frames.append(snap(b))
    pt.wait(0.1)
print("carrying:", b.eval("window.__ship.world.carry?.kind || null"), "x", b.state()["x"] - src, "errors", b.errors)
frames[0].save(OUT / "now-before.png")
frames[-1].save(OUT / "now-after.png")
frames[0].save(OUT / "now.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
# Enlarged, the station and her: before and after, 3x.
box = (330, 150, 630, 300)
pair = Image.new("RGB", (900 * 2 + 10, 450), "white")
pair.paste(frames[0].crop(box).resize((900, 450), Image.NEAREST), (0, 0))
pair.paste(frames[-1].crop(box).resize((900, 450), Image.NEAREST), (910, 0))
pair.save(OUT / "now-close.png")
