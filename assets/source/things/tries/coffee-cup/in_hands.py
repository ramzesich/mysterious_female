"""Each try of the coffee's cup, saucer and tray in her hands in the running game (2026-12-06): the coffee taken at the
Great Outdoors (`?regions=8`), the load's pictures swapped for the try's (trimmed, its foot where the tray's is), the canvas
exactly (the renderer's snapshot); her and it enlarged 4x, and the whole view at 1:1. Into this folder."""
import base64
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402

NAMES = sys.argv[1:] or ["t1-24-s1", "t2-24-s2", "t3-32-s1", "t4-32-s2"]


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


b = pt.Browser(stepped=True)
b.open("?play&at=diner&regions=8")
pt.wait(0.5)
src = b.eval("window.__ship.world.things.find(t => t.id === 'src_coffee').x")
pt.hold_until(b, "left", lambda s: s["x"] <= src + 6, 8)
b.tap("e")
pt.wait(0.3)
pt.hold_until(b, "right", lambda s: s["x"] >= src + 60, 3)       # (a few steps aft, clear of the station: her alone)
pt.wait(0.4)
shots = []
for n in NAMES:
    im = Image.open(HERE / f"{n}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    buf = io.BytesIO(); im.save(buf, "PNG")
    data = base64.b64encode(buf.getvalue()).decode()
    b.eval(f"""new Promise(r => {{ const s = window.__ship, key = 'try-{n}';
        if (s.textures.exists(key)) return r();
        s.textures.once('addtexture-' + key, () => r()); s.textures.addBase64(key, 'data:image/png;base64,{data}'); }})""", settle=True)
    b.eval(f"""(() => {{ const s = window.__ship, cb = s.world.carryBox; cb.items.forEach(i => i.destroy());
        cb.items = [s.add.image(0, 0, 'try-{n}').setOrigin(0.5, 1)]; s.world.add(cb.items); }})()""")
    pt.wait(0.2)
    shots.append((n, snap(b)))
x, y = b.state()["x"], b.state()["y"]
cam = b.eval("[window.__ship.cameras.main.worldView.x, window.__ship.cameras.main.worldView.y]")
cx, cy = (x - cam[0]) * 2, (y - cam[1]) * 2
box = (int(cx - 70), int(cy - 130), int(cx + 70), int(cy + 6))
k = 3
sheet = Image.new("RGB", (len(shots) * (140 * k + 10), 136 * k + 24), "white")
d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(shots):
    sheet.paste(im.crop(box).resize((140 * k, 136 * k), Image.NEAREST), (i * (140 * k + 10), 0))
    d.text((i * (140 * k + 10) + 4, 136 * k + 6), f"{i + 1}: {n}", fill="black")
    im.save(HERE / f"in-game-{n}.png")
sheet.save(HERE / "in-hands.png")
print("errors:", b.errors)
