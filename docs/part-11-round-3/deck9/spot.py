"""A stretch of deck 9 as built, from the renderer, she out of sight; the items' spans marked in yellow with their
labels. Into docs/part-11-round-3/deck9/<name>-<n>.png, at 2x, in parts of at most about 260 game px.

    python docs/part-11-round-3/deck9/spot.py NAME FROM TO [--route promenade] [--mark M:label ...]
    (a mark M-N:label is a span, shaded)"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)


def main():
    a = sys.argv[1:]
    name, a0, z0 = a[0], float(a[1]), float(a[2])
    route = a[a.index("--route") + 1] if "--route" in a else "inside"
    marks = [a[i + 1] for i, v in enumerate(a) if v == "--mark"]
    n = max(1, round((z0 - a0) / 8))
    parts = [(a0 + (z0 - a0) * i / n, a0 + (z0 - a0) * (i + 1) / n) for i in range(n)]
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X((a0 + z0) / 2)}, y: {D9}, route: '{route}'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        for p, q in parts:
            L, R = int(X(p)), int(X(q))
            box = (L, D9 - 150, R, D9 + 4)
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D9 - 72}); }})()")
            b.advance(0.5, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append(img.crop((int(box[0] - v[0]), int(box[1] - v[1]), int(box[2] - v[0]), int(box[3] - v[1]))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    strip = Image.new("RGB", (sum(sh.width for sh in shots), shots[0].height))
    x0 = 0
    for sh in shots:
        strip.paste(sh, (x0, 0))
        x0 += sh.width
    L0 = int(X(a0))
    Z = 2
    big = strip.resize((strip.width * Z, strip.height * Z), Image.NEAREST).convert("RGBA")
    over = Image.new("RGBA", big.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for mk in marks:
        where, label = mk.split(":", 1)
        ends = [float(v) for v in where.split("-")]
        xs = [(int(X(m)) - L0) * Z for m in ends]
        if len(xs) == 2:
            d.rectangle([xs[0], 0, xs[1], big.height], fill=(255, 220, 0, 40))
        for x in xs:
            for y in range(0, big.height, 12):
                d.line([(x, y), (x, y + 6)], fill=(255, 220, 0, 255), width=3)
        tx = xs[0] + 4
        d.rectangle([tx - 2, 4, tx + 7 * len(label) + 2, 18], fill=(0, 0, 0, 200))
        d.text((tx, 5), label, fill=(255, 220, 0, 255))
    for m in range(int(a0), int(z0) + 1):
        x = (int(X(m)) - L0) * Z
        d.line([(x, big.height - 10), (x, big.height)], fill=(255, 255, 255, 255), width=2)
        d.text((x + 3, big.height - 22), str(m), fill=(255, 255, 255, 255))
    big = Image.alpha_composite(big, over).convert("RGB")
    w = 1040
    k = max(1, -(-big.width // w))
    w = -(-big.width // k)
    for i in range(k):
        part = big.crop((i * w, 0, min(big.width, (i + 1) * w), big.height))
        part.save(OUT / f"{name}-{i + 1}.png")
        print(OUT / f"{name}-{i + 1}.png")


if __name__ == "__main__":
    main()
