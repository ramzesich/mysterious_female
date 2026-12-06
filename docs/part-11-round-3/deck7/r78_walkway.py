"""Row 78 made over (2026-12-06): the whole boat walkway, 100 to 232 m, from the renderer, she hidden, stitched from
strips the width of the view, metres marked, the boats' middles marked. Into docs/part-11-round-3/deck7/r78-walkway.png
(two rows, 1x) and r78-walkway-<a>-<b>.png parts.

    python docs/part-11-round-3/deck7/r78_walkway.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402
from ship_layout import PROMENADE  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
A, B, STEP = 98.0, 234.0, 8.0
TOP, BOT = D7 - 170, D7 + 12


def main():
    b = pt.Browser(stepped=True)
    parts = []
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        m = A
        while m < B:
            L, R = int(X(m)), int(X(min(m + STEP, B)))
            b.eval(f"{S}.spawnAt({{x: {(L + R) // 2}, y: {D7}, route: 'walkway'}})")
            pt.wait(0.5)
            b.eval(f"{S}.player.setAlpha(0)")
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {(TOP + BOT) // 2}); }})()")
            b.advance(0.4, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            parts.append(img.crop((int(L - v[0]), int(TOP - v[1]), int(R - v[0]), int(BOT - v[1]))))
            m += STEP
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    W = sum(p.width for p in parts)
    strip = Image.new("RGB", (W, BOT - TOP + 14), (255, 255, 255))
    x = 0
    for p in parts:
        strip.paste(p, (x, 0))
        x += p.width
    d = ImageDraw.Draw(strip)
    L0 = int(X(A))
    for mm in range(int(A) + 2, int(B) + 1, 2):
        xx = int(X(mm)) - L0
        d.line([(xx, BOT - TOP - 6), (xx, BOT - TOP)], fill=(255, 0, 0), width=1)
        d.text((xx - 6, BOT - TOP + 1), str(mm), fill=(0, 0, 0))
    for mm, kind in PROMENADE["boats"]:
        xx = int(X(mm)) - L0
        d.line([(xx, 0), (xx, 8)], fill=(255, 0, 255), width=2)
    strip.save(OUT / "r78-walkway-strip.png")
    half = W // 2
    rows = [strip.crop((0, 0, half, strip.height)), strip.crop((half, 0, W, strip.height))]
    out = Image.new("RGB", (half + (W - half - half), strip.height * 2 + 6), (255, 255, 255))
    out = Image.new("RGB", (max(r.width for r in rows), strip.height * 2 + 6), (255, 255, 255))
    out.paste(rows[0], (0, 0))
    out.paste(rows[1], (0, strip.height + 6))
    out.save(OUT / "r78-walkway.png")
    print(out.size)


if __name__ == "__main__":
    main()
