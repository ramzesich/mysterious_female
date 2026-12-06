"""The burnt gag in the game (2026-12-06): from `?play&at=diner&regions=8`, E held past the orange, at each end of the
station (she faces east at its forward end, west at its aft end); the canvas exactly every 0.1 s from the overflow until
she is back at her checkpoint, cropped round her, into a GIF per side and one sheet; what the game says at each step."""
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
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


b = pt.Browser(stepped=True)
rows = []
for side in ("forward", "aft"):
    b.open("?play&at=diner&regions=8")
    pt.wait(0.4)
    mid, floor = b.eval(f"(t => [t.x, t.y])({W}.things.find(t => t.id === 'src_coffee'))")
    if side == "forward":
        pt.hold_until(b, "left", lambda s: s["x"] <= mid - 30, 8)
        pt.hold_until(b, "right", lambda s: s["x"] >= mid - 26, 3)
    else:
        pt.hold_until(b, "left", lambda s: s["x"] <= mid + 26, 8)
    b.key("e", True)
    pt.wait_js(b, f"{W}.story.pour && {W}.story.pour.ready", 4)
    pt.wait_js(b, f"!{W}.story.pour", 6)
    b.key("e", False)
    frames, log = [], []
    t0 = pt.now()
    while pt.now() - t0 < 3.6:
        st = b.eval(f"""(() => {{ const s = {S}, g = s.worldLayer.list.find(o => o.texture && o.texture.key === 'coffee-burn');
            return [s.mode, g ? g.frame.name : null, s.player.visible, s.alert.visible ? s.alert.text : '',
                    s.alert.img.visible ? [Math.round(s.alert.img.x), Math.round(s.alert.img.y)] : null, Math.round(s.player.x)]; }})()""")
        log.append(f"{pt.now() - t0:4.1f}s {st}")
        cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        im = snap(b)
        cx, cy = (mid - cam[0]) * 2, (floor - cam[1]) * 2
        frames.append(im.crop((int(cx - 150), int(cy - 210), int(cx + 150), int(cy + 10))))
        pt.wait(0.1)
    frames[0].save(HERE / f"burn-{side}.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    print(side, "\n  " + "\n  ".join(log[::3]))
    rows.append((side, [frames[i] for i in (0, 4, 7, 10, 14, 18) if i < len(frames)]))
k = 1
sheet = Image.new("RGB", (6 * 304, 2 * 236), "white")
d = ImageDraw.Draw(sheet)
for r, (side, fs) in enumerate(rows):
    for j, f in enumerate(fs):
        sheet.paste(f, (j * 304, r * 236))
    d.text((4, r * 236 + 222), f"from the {side} end", fill="black")
sheet.save(HERE / "burn-sheet.png")
print("errors:", b.errors)
