"""The burnt gag's smoke in the game (the user, 2026-12-06: "Add a little bit of smoke when she burns herself"): E held
past the orange from the station's forward end; the canvas exactly every 0.1 s through the burn, at game px, enlarged
round her: a sheet and a GIF (smoke-*.png, smoke.gif)."""
import base64
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402

S, W = "window.__ship", "window.__ship.world"


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)


b = pt.Browser(stepped=True)
b.open("?play&at=diner&regions=8")
pt.wait(0.4)
mid, floor = b.eval(f"(t => [t.x, t.y])({W}.things.find(t => t.id === 'src_coffee'))")
pt.hold_until(b, "left", lambda s: s["x"] <= mid - 30, 8)
pt.hold_until(b, "right", lambda s: s["x"] >= mid - 26, 3)
b.key("e", True)
pt.wait_js(b, f"{W}.story.pour && {W}.story.pour.ready", 4)
pt.wait_js(b, f"!{W}.story.pour", 6)
b.key("e", False)
frames = []
for i in range(16):
    cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    im = snap(b)
    cx, cy = mid - cam[0], floor - cam[1]
    frames.append(im.crop((int(cx - 50), int(cy - 80), int(cx + 30), int(cy + 4))))
    pt.wait(0.1)
big = [f.resize((f.width * 4, f.height * 4), Image.NEAREST) for f in frames]
big[0].save(HERE / "smoke.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
pick = [1, 2, 3, 4, 5, 6, 7, 9, 11]
sheet = Image.new("RGB", (len(pick) * (80 * 4 + 6), 84 * 4 + 16), "white")
d = ImageDraw.Draw(sheet)
for j, i in enumerate(pick):
    sheet.paste(big[i], (j * (80 * 4 + 6), 0))
    d.text((j * (80 * 4 + 6) + 3, 84 * 4 + 2), f"{i / 10:.1f} s", fill="black")
sheet.save(HERE / "smoke-sheet.png")
print("errors:", b.errors)
