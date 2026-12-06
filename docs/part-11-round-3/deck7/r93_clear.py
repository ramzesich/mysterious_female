"""Row 93 (2026-12-06): the user's "clear the two seats, one on each side of the line", read three ways, from the
renderer, she out of sight: AK the old man (226.05 m) and the boy (227.95 m) out of their seats, three empty seats;
AL the empty seat (227.0 m) and the boy's seat taken out, a gap of two seats; AM the old man's and the boy's seats taken
out, the empty one left between. Into docs/part-11-round-3/deck7/r93-clear.png.

    python docs/part-11-round-3/deck7/r93_clear.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
L = int(X(221.5))
BOX = (L, D7 - 96, L + 478, D7 + 4)
SEATS = {"old": int(X(226.05)), "empty": int(X(227.0)), "boy": int(X(227.95))}
WAYS = [("AK", {"old": "seat", "boy": "seat"}), ("AL", {"empty": "out", "boy": "out"}), ("AM", {"old": "out", "boy": "out"})]


def find(name):
    return f"""(() => {{ const all = []; const walk = o => {{ if (o.list) o.list.forEach(walk); all.push(o); }};
        {S}.children.list.forEach(walk);
        return all.find(o => o.type === 'Image' && o.texture.key === 'shipart' && Math.round(o.x) === {SEATS[name]}
        && Math.abs(o.y - {D7}) < 2 && /audience|theatre-seat/.test(o.frame.name)); }})()"""


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(226.0)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 48}); }})()")
        frames = {n: b.eval(f"({find(n)}).frame.name") for n in SEATS}
        for label, way in WAYS:
            for n in SEATS:
                b.eval(f"(o => {{ o.setVisible(true); o.setFrame('{frames[n]}'); }})({find(n)})")
            for n, what in way.items():
                if what == "seat":
                    b.eval(f"({find(n)}).setFrame('theatre-seat-side-w6')")
                else:
                    b.eval(f"({find(n)}).setVisible(false)")
            b.advance(0.2, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append((label, img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1])))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = shots[0][1].width * Z, shots[0][1].height * Z
    sheet = Image.new("RGB", (w, (h + 30) * len(shots)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (label, s) in enumerate(shots):
        y = i * (h + 30)
        d.text((8, y + 8), label, fill=(0, 0, 0))
        sheet.paste(s.resize((w, h), Image.NEAREST), (0, y + 26))
    sheet.save(OUT / "r93-clear.png")


if __name__ == "__main__":
    main()
