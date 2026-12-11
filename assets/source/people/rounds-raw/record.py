"""His round recorded from the running game (2026-12-11): the renderer's snapshot (halved) every `STEP` s of game time, her
hidden, a crop round him; into %TEMP%/bumbusik-fill/rounds/ as a GIF (100 ms a frame, every frame of game time) and a strip.
    python record.py [seconds] [start m]"""
import base64
import io
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402

T = Path(os.environ["TEMP"]) / "bumbusik-fill" / "rounds"
SECS = float(sys.argv[1]) if len(sys.argv) > 1 else 12
AT = float(sys.argv[2]) if len(sys.argv) > 2 else 169.0
STEP = 0.1
R = "window.__ship.world.movers.find(m => m.def && m.def.id === 'haz_steward_rounds')"


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)


b = pt.Browser(stepped=True)
b.open("?play&at=fwd8&cards=all")
pt.wait(0.3)
# (She stands out of his way, aft of his first park, hidden; the camera held on his stretch at `AT`.)
b.teleport(480 + 158.0 * 48, 992)
b.eval("window.__ship.player.setAlpha(0)")
pt.wait(0.5)
b.eval(f"(() => {{ const c = window.__ship.cameras.main; c.stopFollow(); c.centerOn({480 + AT * 48}, 940); }})()")
pt.wait(0.8)
frames, log = [], []
for k in range(int(SECS / STEP)):
    pt.wait(STEP - 1 / 60)
    im = snap(b)
    cam = b.eval("(() => { const c = window.__ship.cameras.main; return { x: c.worldView.x, y: c.worldView.y }; })()")
    st = pt.js(b, f"(r => [r.state, Math.round(r.x)])({R})")
    log.append(st)
    frames.append(im)
b.close()
big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
big[0].save(T / "round.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
pick = frames[::max(1, len(frames) // 16)][:16]
w, h = pick[0].size
strip = Image.new("RGB", (w * 4, (h // 2) * 4))
for i, f in enumerate(pick):
    strip.paste(f.crop((0, h // 4, w, h // 4 + h // 2)), ((i % 4) * w, (i // 4) * (h // 2)))
strip.save(T / "round-strip.png")
print(log[::5])
