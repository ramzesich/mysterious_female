"""BW's tarp stack placed (2026-12-06): each cut try laid in the running game in the walkway's bay at its depth (behind
her, the walkway's railing in front), its forward end at 138.6 m, from the renderer; she beside it, facing it. Into
docs/part-11-round-3/deck7/r78-tarp-place.png (3x) and -1x.png.

    python docs/part-11-round-3/deck7/r78_tarp_place.py 1 2"""
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets" / "source" / "things" / "tarp"
S = "window.__ship"
L, R = int(X(131.0)), int(X(143.5))


def main():
    tries = sys.argv[1:] or ["1"]
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        for n in tries:
            data = base64.b64encode((SRC / f"cut{n}.png").read_bytes()).decode()
            b.eval(f"window.__ship.textures.addBase64('tarp{n}', 'data:image/png;base64,{data}')")
        pt.wait(0.5)
        for n in tries:
            b.eval(f"{S}.spawnAt({{x: {X(136.6)}, y: {D7}, route: 'walkway'}})")
            pt.wait(0.6)
            b.eval(f"{S}.player.setFlipX(false)")
            b.eval(f"""(() => {{ const s = {S}, w = s.world;
                (window.__tarp || []).forEach(i => i.destroy());
                const img = s.add.image({X(138.6)} - 100, {D7}, 'tarp{n}').setOrigin(0, 1).setDepth(w.depthFor('walkway') - 0.01);
                w.add([img]); window.__tarp = [img]; }})()""")
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
            b.advance(0.4, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append((n, img.crop((int(L - v[0]), int(D7 - 100 - v[1]), int(R - v[0]), int(D7 + 8 - v[1])))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = shots[0][1].width * Z, shots[0][1].height * Z
    out = Image.new("RGB", (w, len(shots) * (h + 16)), (255, 255, 255))
    one = Image.new("RGB", (shots[0][1].width, len(shots) * (shots[0][1].height + 4)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for k, (n, t) in enumerate(shots):
        out.paste(t.resize((w, h), Image.NEAREST), (0, k * (h + 16)))
        d.text((3, k * (h + 16) + h + 2), f"try {n}", fill=(0, 0, 0))
        one.paste(t, (0, k * (t.height + 4)))
    out.save(OUT / "r78-tarp-place.png")
    one.save(OUT / "r78-tarp-place-1x.png")


if __name__ == "__main__":
    main()
