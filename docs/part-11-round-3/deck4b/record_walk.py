"""Deck 4's fill in the running game: she starts at a metre and runs (or walks) one way with real keys, the camera on a
stretch, a frame every 0.1 s from the renderer's snapshot, onto a sheet `walks/<name>.png` (and its frames as a GIF), her
state beside each (mode, metre, a scare's scenario).

    python record_walk.py NAME START_M (left|right) SECONDS VIEW_FROM_M VIEW_TO_M [--wait JS] [--hop M] [--url ?...]

`--wait JS`: a condition in the page to wait for before she sets off (a phase of the thing); `--hop M`: Space as she
passes that metre; `--stop M`: let go of the key there."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import playtest as pt
import walk
from playtest import exact_x as x_of, floor_y
from PIL import Image, ImageDraw

OUT = Path(__file__).parent / "walks"
OUT.mkdir(exist_ok=True)
S, W = walk.S, walk.W
a = argparse.ArgumentParser()
a.add_argument("name"); a.add_argument("start", type=float); a.add_argument("way"); a.add_argument("secs", type=float)
a.add_argument("v0", type=float); a.add_argument("v1", type=float)
a.add_argument("--wait", default=""); a.add_argument("--hop", type=float, default=None); a.add_argument("--stop", type=float, default=None)
a.add_argument("--wait-at", type=float, default=None); a.add_argument("--url", default="?reset&play&at=deck4"); a.add_argument("--deck", type=int, default=4); a.add_argument("--still", action="store_true")
o = a.parse_args()
b = pt.Browser(stepped=True)
shots = []
try:
    b.open(o.url, start=None)
    b.wait(0.6)
    fy = floor_y(o.deck)
    # (`--wait-at`: where she stands while the thing comes round, out of its way; then put at the start.)
    b.eval(f"(() => {{ const s = {S}; s.spawnAt({{x: {x_of(o.wait_at if o.wait_at is not None else o.start)}, y: {fy}, route: 'inside'}}); }})()")
    b.wait(1.2)
    if o.wait:
        for _ in range(300):
            if b.eval(f"!!({o.wait})"):
                break
            b.advance(0.05)
    if o.wait_at is not None:
        b.eval(f"(() => {{ const s = {S}, p = s.player; p.x = {x_of(o.start)}; p.body.x = p.x - p.body.width / 2; }})()")
    mid, wid = x_of((o.v0 + o.v1) / 2), int((o.v1 - o.v0) * 48)
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({mid}, {fy - 62}); }})()")
    key = "left" if o.way == "left" else "right"
    if not o.still:
        b.key(key, True)
    held, hopped = not o.still, False
    for k in range(int(o.secs * 10)):
        b.advance(0.1)
        st = walk.js(b, f"[{S}.mode, Math.round({S}.player.x), {S}.lastMishap?.id ?? '', {S}.player.visible ? 1 : 0]")
        m = (st[1] - 480) / 48
        if o.hop is not None and not hopped and ((key == "left" and m <= o.hop) or (key == "right" and m >= o.hop)):
            b.key("space", True); b.advance(0.05); b.key("space", False)
            hopped = True
        if held and o.stop is not None and ((key == "left" and m <= o.stop) or (key == "right" and m >= o.stop)):
            b.key(key, False)
            held = False
        img = walk.snap(b)
        sx, sy = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        x, y = round(mid - sx), round(fy - sy)
        shots.append((f"{k / 10:.1f} {st[0]} {m:.1f} {st[2]}", img.crop((x - wid // 2, y - 110, x + wid // 2, y + 8))))
    if held:
        b.key(key, False)
finally:
    b.close()
w, h = shots[0][1].size
cols = max(1, 1600 // w)
out = Image.new("RGB", (cols * w, ((len(shots) + cols - 1) // cols) * (h + 12)), (255, 255, 255))
d = ImageDraw.Draw(out)
for i, (tag, im) in enumerate(shots):
    x, y = (i % cols) * w, (i // cols) * (h + 12)
    out.paste(im.convert("RGB"), (x, y + 12))
    d.text((x + 2, y), tag, fill=(200, 0, 0))
out.save(OUT / f"{o.name}.png")
seq = [im.convert("RGB").resize((w * 2, h * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for _, im in shots]
seq[0].save(OUT / f"{o.name}.gif", save_all=True, append_images=seq[1:], duration=100, loop=0)
print(OUT / f"{o.name}.png", len(shots))
