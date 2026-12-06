"""BW's tarp flapping in place (2026-12-06): the bay shot from the renderer twice, without the tarp and with a magenta
panel at the tarp's depth (what covers the panel is in front of it: the walkway's railing); each tarp frame laid
between the two, on one round of its clock at 10 frames a second: the lull (lying on the deck) 2 s, the lift (2-8), the
flutter (flutter 1-8 twice), the settle (1-5, then lying). Into docs/part-11-round-3/deck7/r78-tarp-loop.gif (3x) and
r78-tarp-loop.png (the moments side by side).

    python docs/part-11-round-3/deck7/r78_tarp_loop.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
FR = ROOT / "assets" / "source" / "things" / "tarp" / "frames"
S = "window.__ship"
L, R = int(X(131.6)), int(X(142.1))
TOP = D7 - 100
LEFT = int(X(138.6)) - 100              # the tarp canvas's left; its bottom row on the floor


def shots():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(125.0)}, y: {D7}, route: 'walkway'}})")
        pt.wait(0.6)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 50}); }})()")
        b.advance(0.4, draw=False)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        box = (int(L - v[0]), int(TOP - v[1]), int(R - v[0]), int(D7 + 8 - v[1]))
        a = walk.snap(b).crop(box)
        b.eval(f"""(() => {{ const s = {S}, w = s.world;
            const g = s.add.rectangle({LEFT}, {D7}, 256, 80, 0xff00ff).setOrigin(0, 1).setDepth(w.depthFor('walkway') - 0.01);
            w.add([g]); }})()""")
        b.advance(0.2, draw=False)
        m = walk.snap(b).crop(box)
        print("errors:", b.eval("window.__errors || []"))
        return a.convert("RGBA"), m.convert("RGB")
    finally:
        b.close()


def main():
    a, m = shots()
    mp = m.load()
    front = Image.new("L", a.size, 0)
    fp = front.load()
    ox, oy = LEFT - L, (D7 - 80) - TOP
    for y in range(a.height):
        for x in range(a.width):
            inside = ox <= x < ox + 256 and oy <= y < oy + 80
            if inside and mp[x, y] != (255, 0, 255):
                fp[x, y] = 255
    LIFT, SETTLE = (sys.argv[1:] + ["lift-b", "settle-b"])[:2]
    seq = [f"{LIFT}-0"] * 20 + [f"{LIFT}-{i}" for i in range(2, 9)] + [f"flutter-{i}" for i in range(1, 9)] * 2 \
        + [f"{SETTLE}-{i}" for i in range(1, 6)]
    Z = 3
    frames = []
    cache = {}
    for name in seq:
        if name not in cache:
            t = a.copy()
            t.alpha_composite(Image.open(FR / f"{name}.png").convert("RGBA"), (ox, oy))
            t.paste(a, (0, 0), front)
            cache[name] = t.convert("RGB").resize((a.width * Z, a.height * Z), Image.NEAREST)
        frames.append(cache[name])
    frames[0].save(OUT / "r78-tarp-loop.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    picks = [f"{LIFT}-0", f"{LIFT}-4", f"{LIFT}-6", "flutter-3", f"{SETTLE}-3", f"{SETTLE}-5"]
    w, h = frames[0].size
    sheet = Image.new("RGB", (w * 2 + 8, (h + 14) * 3), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, n in enumerate(picks):
        x, y = (k % 2) * (w + 8), (k // 2) * (h + 14)
        sheet.paste(cache[n], (x, y))
        d.text((x + 3, y + h + 1), n, fill=(0, 0, 0))
    sheet.save(OUT / "r78-tarp-loop.png")
    print(len(seq), "frames", w, h)


if __name__ == "__main__":
    main()
