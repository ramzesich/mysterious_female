"""Row 93's wash, a few strengths (2026-12-06, the user: "Add him a little bit of wash. Let me see a few versions"): the
balcony from the renderer with her beside him at 224.9 m, his still (the ladder, the lamp, his work's frame 0, as
tools/build_stagetech.py's sheet) washed toward the corridor wall as every wash in the game is (tools/build_people.py's
`washed`): none (as built), 6% (the theatre's seats and stage pieces), 10%, 14%; the BF.. letters; the discharge's drawing hidden too. Into
docs/part-11-round-3/deck7/r93-wash.png.

    python docs/part-11-round-3/deck7/r93_wash.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402
from build_people import washed  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
L = f"{S}.world.movers.find(m => m.def?.id === 'haz_lamp_7')"
MID = 11373
BOX = (MID - 110, D7 - 150, MID + 90, D7 + 4)
WAYS = [("as built", 0), ("BF 6%", 0.06), ("BG 10%", 0.10), ("BH 14%", 0.14)]


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=lamp7", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(224.9)}, y: {D7}, route: 'inside'}})")
        b.wait(0.5)
        b.eval(f"(m => [m.ladder, m.lamp, m.man, m.g].forEach(o => o.setVisible(false)))({L})")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({MID}, {D7 - 72}); }})()")
        b.advance(0.3, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        left, top = b.eval(f"(m => [m.def.left, m.def.top])({L})")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    shot = img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGBA")
    sheet = Image.open(ROOT / "assets/ship/stagetech.png").convert("RGBA")
    parts = [sheet.crop((f * 88, 0, f * 88 + 88, 136)) for f in (0, 1, 2)]
    Z = 3
    w, h = shot.width * Z, shot.height * Z
    out = Image.new("RGB", (w * 2 + 6, (h + 24) * 2), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for i, (label, k) in enumerate(WAYS):
        fr = shot.copy()
        for p in parts:
            fr.alpha_composite(washed(p, k) if k else p, (left - BOX[0], top - BOX[1]))
        x, y = (i % 2) * (w + 6), (i // 2) * (h + 24)
        d.text((x + 4, y + 6), label, fill=(0, 0, 0))
        out.paste(fr.convert("RGB").resize((w, h), Image.NEAREST), (x, y + 22))
    out.save(OUT / "r93-wash.png")


if __name__ == "__main__":
    main()
