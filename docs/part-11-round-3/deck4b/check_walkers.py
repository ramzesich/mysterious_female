"""Deck 4's walkers in the running game (42, 49, 45): she hidden and kept safe, the camera on each walker's stretch, a
frame every 0.2 s from the renderer's snapshot, laid out on a sheet (`walkers/<id>.png`); then the tourist's first bump
(she runs into him from aft), frames every 0.1 s through the map's close-up and her getting up (`walkers/first.png`)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import playtest as pt
import walk
from playtest import exact_x as x_of, floor_y
from PIL import Image, ImageDraw

OUT = Path(__file__).parent / "walkers"
OUT.mkdir(exist_ok=True)
S, W = walk.S, walk.W


def sheet(name, shots, cols=6):
    w, h = shots[0][1].size
    out = Image.new("RGB", (cols * w, ((len(shots) + cols - 1) // cols) * (h + 12)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for i, (tag, im) in enumerate(shots):
        x, y = (i % cols) * w, (i // cols) * (h + 12)
        out.paste(im.convert("RGB"), (x, y + 12))
        d.text((x + 2, y), tag, fill=(200, 0, 0))
    out.save(OUT / f"{name}.png")
    print(OUT / f"{name}.png", len(shots))


def grab(b, cx, fy, wid=220, hi=100):
    img = walk.snap(b)
    sx, sy = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    x, y = round(cx - sx), round(fy - sy)
    return img.crop((x - wid // 2, y - hi, x + wid // 2, y + 6))


which = sys.argv[1:] or ["walk", "first"]
b = pt.Browser(stepped=True, closeups=True) if "first" in which else pt.Browser(stepped=True)
try:
    fy = floor_y(4)
    if "walk" in which:
        b.open("?reset&play&at=deck4", start=None)
        b.wait(0.6)
        for qid, a, z, secs in [q for q in (("haz_minibar_4", 84.4, 88.4, 9), ("haz_towelman_4", 172.0, 181.0, 16), ("haz_lost_4", 23.6, 28.2, 12)) if not sys.argv[2:] or q[0] in sys.argv[2:]]:
            mid = x_of((a + z) / 2)
            b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.safeUntil = 1e12; s.spawnAt({{x: {x_of(a - 6 if a > 40 else z + 9)}, y: {fy}, route: 'inside'}}); }})()")
            b.wait(0.5)
            b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; c.stopFollow(); c.centerOn({mid}, {fy - 60}); }})()")
            shots = []
            for k in range(int(secs * 5)):
                b.advance(0.2)
                q = walk.js(b, f"(() => {{ const q = {W}.people.list.find(p => p.id === '{qid}_1'); return q ? [Math.round(q.x), q.lookUntil ? 1 : 0, q.ajarOn ? 1 : 0] : null; }})()")
                shots.append((f"{k * 0.2:.1f} {round((q[0] - 480) / 48, 2) if q else '-'} {'back' if q and q[1] else ''} {'ajar' if q and q[2] else ''}",
                               grab(b, mid, fy, wid=int((z - a) * 48) + 60)))
            sheet(qid, shots, cols=5)
    if "first" in which:
        b.open("?reset&play&at=deck4", start=None)
        b.wait(0.6)
        # (He paces 24.1 to 27.6 m; she comes from aft, from 31.5 m, running forward.)
        b.eval(f"(() => {{ const s = {S}; s.spawnAt({{x: {x_of(28.6)}, y: {fy}, route: 'inside'}}); }})()")
        b.wait(1.2)
        # (Until he walks aft toward her, from his door: head on.)
        for _ in range(200):
            q = walk.js(b, f"(() => {{ const q = {W}.people.list.find(p => p.id === 'haz_lost_4_1'); return [q.lookUntil ? 1 : 0, q.dir, Math.round(q.x), q.moving]; }})()")
            if not q[0] and q[3] > 0 and q[2] < x_of(25.6):
                break
            b.advance(0.1)
        shots = []
        b.key("left", True)
        for k in range(70):
            b.advance(0.1)
            st = walk.js(b, f"[{S}.mode, Math.round({S}.player.x), {S}.viewing ? 1 : 0, {S}.player.visible ? 1 : 0]")
            if k > 30:
                b.key("left", False)
            if st[2] and k % 3:
                b.tap("e")
            shots.append((f"{k / 10:.1f} {st[0]} {round((st[1] - 480) / 48, 2)} {'VIEW' if st[2] else ''}", grab(b, x_of(26.5), fy, wid=300, hi=120)))
        print("flag", walk.js(b, f"{W}.progress.has('tourist_map')"), "where", walk.js(b, f"Math.round(({S}.player.x - 480) / 48 * 10) / 10"))
        sheet("first", shots, cols=6)
finally:
    b.close()
