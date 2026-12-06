"""Row 23's two puffs (2026-12-06), drawn in the running game by rule as Bliss's fog is (soft circles, pale pink and
white, over her depth), for the user to choose: EN at arm's length aft (174.0 to 175.6 m at her hand's height), EO round
her wrist (173.2 to 174.4 m). The shopper as she stands (her spray clip is not made yet); Bumbusik at 176.2 m for
scale. Into docs/part-11-round-3/deck7/r23-puffs.png (3x).

    python docs/part-11-round-3/deck7/r23_puffs.py"""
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
L, R = int(X(172.4)), int(X(176.8))
HAND = D7 - 34                      # her hand's height (her arm at her chest)

# Each puff: (x from, x to, its middle's height at each end, its radius at each end).
PUFFS = {
    "EN": (X(174.0), X(175.6), (HAND, HAND - 6), (3, 10)),
    "EO": (X(173.2), X(174.4), (HAND - 4, HAND - 4), (9, 9)),
}


def draw(b, key):
    x0, x1, (y0, y1), (r0, r1) = PUFFS[key]
    eo = key == "EO"
    b.eval(f"""(() => {{ const s = {S}, w = s.world;
        if (w._mock) w._mock.destroy();
        const g = w._mock = s.add.graphics().setDepth(s.DEPTH.player + 0.04); w.add([g]);
        for (let i = 0; i < 34; i++) {{
            const f = (i * 0.618) % 1, sx = Math.sin(i * 2.3), sy = Math.cos(i * 1.7);
            const x = {x0} + f * ({x1} - {x0}) + sx * 2;
            const r = {r0} + f * ({r1} - {r0}) + (i * 13) % 3 - 1;
            const y = {y0} + f * ({y1} - {y0}) + sy * ({ 'r * 0.6' if eo else 'r * 0.5'});
            const c = i % 3 ? 0xfbd9e4 : (i % 2 ? 0xffffff : 0xf2b6c9);
            g.fillStyle(c, 0.42 - f * 0.12).fillCircle(x, y, r);
        }} }})()""")


def main():
    b = pt.Browser(stepped=True)
    shots = {}
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(176.2)}, y: {D7}}})")
        pt.wait(1.0)
        b.eval(f"{S}.player.setFlipX(true)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
        for key in PUFFS:
            draw(b, key)
            b.advance(0.3, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots[key] = img.crop((int(L - v[0]), int(D7 - 100 - v[1]), int(R - v[0]), int(D7 + 4 - v[1]))).convert("RGB")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = shots["EN"].width * Z, shots["EN"].height * Z
    sheet = Image.new("RGB", (w * 2 + 12, h + 22), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (k, s) in enumerate(shots.items()):
        sheet.paste(s.resize((w, h), Image.NEAREST), (i * (w + 12), 0))
        d.text((i * (w + 12) + 4, h + 5), k, fill=(0, 0, 0))
    sheet.save(OUT / "r23-puffs.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
