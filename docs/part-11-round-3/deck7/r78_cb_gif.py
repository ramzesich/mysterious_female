"""CB in place (2026-12-06): she runs aft into the flapping tarp on the walkway (her own run frames, 11 px a frame, the
world's flutter), is caught at the flap's reach (the gag's first frame is that very picture), and the two clips play
(wrap-a 1-16, off-b 1-16, the world's corner hidden: the stack bare), ending on the world's lying corner and her own
standing frame. Over the bay from the renderer, with a magenta panel's shot for what stands in front (the railing).
At 80 ms a frame. Into docs/part-11-round-3/deck7/r78-cb.gif (3x) and r78-cb.png (moments).

    python docs/part-11-round-3/deck7/r78_cb_gif.py [phase wrap-clip]     (4 wrap-a by default; 0 wrap0-b, 2 wrap2-b,
                                                                            6 wrap6-a: r78-cb-<phase>.gif)"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
TARP = ROOT / "assets" / "source" / "things" / "tarp"
S = "window.__ship"
L, R = int(X(129.6)), int(X(142.1))
TOP = D7 - 100
LEFT = int(X(138.6)) - 100
meta = json.load(open(ROOT / "assets/sprites/her.json"))
sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
CELL, COLS = meta["cell"], meta["cols"]


def her(clip, i):
    n = meta["anims"][clip][i]
    return sheet.crop(((n % COLS) * CELL, (n // COLS) * CELL, (n % COLS + 1) * CELL, (n // COLS + 1) * CELL))


def shots():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(124.0)}, y: {D7}, route: 'walkway'}})")
        pt.wait(0.6)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 50}); }})()")
        b.advance(0.4, draw=False)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        box = (int(L - v[0]), int(TOP - v[1]), int(R - v[0]), int(D7 + 8 - v[1]))
        a = walk.snap(b).crop(box)
        b.eval(f"""(() => {{ const s = {S}, w = s.world;
            const g = s.add.rectangle({L}, {D7}, {R - L}, 100, 0xff00ff).setOrigin(0, 1).setDepth(s.player.depth - 0.001);
            w.add([g]); }})()""")
        b.advance(0.2, draw=False)
        m = walk.snap(b).crop(box)
        print("errors:", b.eval("window.__errors || []"))
        return a.convert("RGBA"), m.convert("RGB")
    finally:
        b.close()


def main():
    phase, wrap = (int(sys.argv[1]), sys.argv[2]) if len(sys.argv) > 2 else (4, "wrap-a")
    tag = "" if wrap == "wrap-a" else f"-{phase}"
    a, m = shots()
    mp = m.load()
    front = Image.new("L", a.size, 0)
    fp = front.load()
    for y in range(a.height - 8):
        for x in range(a.width):
            if mp[x, y] != (255, 0, 255):
                fp[x, y] = 255
    ox, oy = LEFT - L, (D7 - 80) - TOP              # the tarp canvas in the shot
    gx, gy = ox - 64, oy - 16                        # the gag canvas
    bare = Image.open(TARP / "board-bare.png").convert("RGBA")

    def frame(tarp, layers):
        t = a.copy()
        t.alpha_composite(tarp, (ox, oy))
        for im, (x, y) in layers:
            t.alpha_composite(im, (x, y))
        t.paste(a, (0, 0), front)
        return t

    seq = []
    flut = [f"flutter-{i}" for i in (5, 6, 7, 8, 1, 2, 3, 4)]
    for k in range(12, 0, -1):
        tarp = Image.open(TARP / "frames" / f"{flut[(12 - k) % 8]}.png").convert("RGBA") if k > 1 else \
            Image.open(TARP / "frames" / "flutter-8.png").convert("RGBA")
        seq.append(("run", frame(tarp, [(her("run", (phase - k) % 8), (gx + 7 - 11 * k, gy + 96 - CELL))])))
    for clip in (wrap, "off-b"):
        for i in range(0 if clip == wrap else 1, 17):
            g = Image.open(TARP / "gag" / "frames" / f"{clip}-{i}.png").convert("RGBA")
            seq.append((f"{clip}-{i}", frame(bare, [(g, (gx, gy))])))
    lying = Image.open(TARP / "frames" / "lift-b-0.png").convert("RGBA")
    for _ in range(6):
        seq.append(("end", frame(lying, [(her("stand", 0), (gx + 19, gy + 96 - CELL))])))
    Z = 3
    big = [t.convert("RGB").resize((a.width * Z, a.height * Z), Image.NEAREST) for _, t in seq]
    big[0].save(OUT / f"r78-cb{tag}.gif", save_all=True, append_images=big[1:], duration=80, loop=0)
    picks = [11, 12, 15, 20, 26, 30, 34, 40, 46, 49]
    w, h = big[0].size
    sheet_ = Image.new("RGB", (w * 2 + 8, (h + 14) * 5), (255, 255, 255))
    d = ImageDraw.Draw(sheet_)
    for k, i in enumerate(picks):
        x, y = (k % 2) * (w + 8), (k // 2) * (h + 14)
        sheet_.paste(big[i], (x, y))
        d.text((x + 3, y + h + 1), seq[i][0], fill=(0, 0, 0))
    sheet_.save(OUT / f"r78-cb{tag}.png")
    print(len(seq), "frames")


if __name__ == "__main__":
    main()
