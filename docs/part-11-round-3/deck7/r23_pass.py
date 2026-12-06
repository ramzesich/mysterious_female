"""Row 23, EK (2026-12-06): the carton as it passes the shopper, she riding on it, from the renderer: the carton set at
three places across her (174.4, 173.8, 173.2 m). Into docs/part-11-round-3/deck7/r23-pass.png (3x).

    python docs/part-11-round-3/deck7/r23_pass.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
L, R = int(X(172.0)), int(X(175.6))


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        for m in (174.4, 173.8, 173.2):
            x = X(m)
            b.eval(f"""(() => {{ const s = {S}, d = s.world.movers.find(q => q.span); d.def.roll = 0;
                d.x = d.img.x = d.zone.x = {x}; d.zone.body.updateFromGameObject();
                s.spawnAt({{x: {x}, y: {D7} - d.h - 2}}); }})()""")
            b.advance(1.5, draw=False)
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
            b.advance(0.3, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append(img.crop((int(L - v[0]), int(D7 - 110 - v[1]), int(R - v[0]), int(D7 + 4 - v[1]))).convert("RGB"))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = shots[0].width * Z, shots[0].height * Z
    sheet = Image.new("RGB", (w * 3 + 16, h), (255, 255, 255))
    for i, s in enumerate(shots):
        sheet.paste(s.resize((w, h), Image.NEAREST), (i * (w + 8), 0))
    sheet.save(OUT / "r23-pass.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
