"""A tangerine thrown onto the shuffleboard's lane with real keys, and what comes of it; her trip forward. A GIF and a strip of each."""
import sys, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; H = f"{S}.world.story.shuffle"; F = ImageFont.truetype("arialbd.ttf", 20); b = pt.Browser(stepped=True)
def strip(fr, pick, name, crop, cols=3, z=2):
    w, h = (crop[2] - crop[0]) * z, (crop[3] - crop[1]) * z; o = Image.new("RGB", (cols * (w + 4), -(-len(pick) // cols) * (h + 26)), "white"); d = ImageDraw.Draw(o)
    for k, t in enumerate(pick): q = min(fr, key=lambda q: abs(q[0] - t)); x, y = k % cols * (w + 4), k // cols * (h + 26); o.paste(q[1].crop(crop).resize((w, h), 0), (x, y + 24)); d.text((x + 4, y), f"{q[0]:.1f} s", fill="black", font=F)
    o.save(HERE / f"{name}.png"); g = [im.resize((960, 540), 0) for _, im in fr]; g[0].save(HERE / f"{name}.gif", save_all=True, append_images=g[1:], duration=70, loop=0)
def film(s):
    t0 = pt.now(); fr = []
    while pt.now() - t0 < s: fr.append((pt.now() - t0, walk.snap(b).convert("RGB"))); pt.wait(.07)
    return fr
try:
    b.open("?play&at=shuffle12&tangerines=infinite&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(.5)
    b.teleport(8345, pt.D12); pt.wait(.3); b.key("left", True); pt.wait(.1); b.key("left", False); pt.wait_js(b, f"{H}.turn === 1 && {H}.t < 80", 9); b.tap("f"); pt.wait(.5); pt.hold_until(b, "left", lambda s: s["x"] < 8232, 3); fr = film(8.5)
    print(b.eval(f"JSON.stringify([{H}.state(), {S}.loose.all.map(t => [Math.round(t.img.x), t.resting])])"), b.state()["x"], b.errors[:2]); strip(fr, [0.2, 0.7, 2.9, 3.2, 3.4, 3.7, 4.2, 5.2, 7.0], "disc-tangerine", (20, 88, 340, 178), 3, 2)
    b.eval(f"{S}.loose.all.slice().forEach(t => {S}.loose.remove(t)); 1"); mid = b.eval(f"({H}.sides[0].rest+{H}.sides[1].rest)/2"); b.teleport(mid + 60, pt.D12); pt.wait_js(b, f"{H}.turn === 0 && {H}.t > 1250 && {H}.t < 1400", 9); fr = []; t0 = pt.now(); b.key("left", True)
    while pt.now() - t0 < 2.2:
        fr.append((pt.now() - t0, walk.snap(b).convert("RGB"))); pt.wait(.07)
        if b.eval(f"{S}.lastMishap?.what === 'disc'"): b.key("left", False)
    print(b.eval(f"{S}.lastMishap?.id")); strip(fr, [0.1, 0.4, 0.55, 0.75, 0.95, 1.5], "disc-trip", (120, 60, 360, 180))
finally: b.close()
