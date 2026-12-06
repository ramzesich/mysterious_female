"""Row 31's layouts (2026-12-06): Tradewinds (deck 7, 171 to 187 m) as built and with its aft props moved to make room
for the duty-free carton; the carton a flat stand-in box on a dolly (24 x 20 px, the plan's height), not its picture.
Made in the test browser only: the map's props and the tangerine's x changed as the JSON is parsed. She at 180.25 m for
scale. Strips inside the camera's view, joined. Into docs/part-11-round-3/deck7/r31-layouts.png (2x).

    python docs/part-11-round-3/deck7/r31_layouts.py"""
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
S = "window.__ship"
A, B = 171.0, 187.0
L, R = int(X(A)), int(X(B))
TOP, BOT = D7 - 100, D7 + 8
STRIP = 7 * 48
# Each: (label, {prop frame prefix: (old m, new m)}, tangerine m or None, carton m or None)
LAYOUTS = [
    ("as built", {}, None, None),
    ("DL: by the chocolates (sunglasses, basket + tangerine, handbags each moved forward)",
     {"sunglasses-stand": (181.0, 180.9), "shop-basket": (182.2, 182.0), "handbag-shelf": (183.6, 183.0)}, 182.01, 184.0),
    ("DM: by the liquor shelf, at the shop's forward end (nothing moved)", {}, None, 174.55),
    ("DN: between the handbags and the chocolates (nothing moved)", {}, None, 184.3),
]


def strip(b, l, r):
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(l + r) // 2}, {D7 - 60}); }})()")
    b.advance(0.4, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(l - v[0]), int(TOP - v[1]), int(r - v[0]), int(BOT - v[1])))


def shoot(moves, tan, carton):
    b = pt.Browser(stepped=True)
    try:
        mv = {k: [round(X(a)), round(X(c))] for k, (a, c) in moves.items()}
        tx = round(X(tan)) if tan else 0
        b.send("Page.addScriptToEvaluateOnNewDocument", source=f"""(() => {{ const parse = JSON.parse; const MV = {json.dumps(mv)};
            JSON.parse = function (...args) {{ const r = parse.apply(this, args);
                try {{
                    for (const layer of (r && r.layers) || []) for (const o of layer.objects || []) {{
                        if (o.type !== 'prop') continue;
                        const f = (o.properties || []).find(p => p.name === 'frame');
                        if (!f) continue;
                        for (const [k, [a, c]] of Object.entries(MV))
                            if (f.value.startsWith(k + '-') && Math.abs(o.x - a) <= 1) {{ o.x = c; window.__moved = (window.__moved || 0) + 1; }}
                    }}
                    if ({tx} && r && r.ents) for (const e of r.ents) if (e.id === 'tan_7_tradewinds') e.x = {tx};
                }} catch (e) {{}}
                return r; }}; }})();""")
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        print("moved:", b.eval("window.__moved || 0"))
        b.eval(f"{S}.spawnAt({{x: {X(180.25)}, y: {D7}}})")
        pt.wait(1.0)
        if carton:
            cx = round(X(carton))
            b.eval(f"""(() => {{ const s = {S}; const g = s.add.graphics();
                g.fillStyle(0x3a3a44); g.fillRect({cx - 12}, {D7 - 5}, 24, 3);
                g.fillStyle(0x222228); g.fillRect({cx - 10}, {D7 - 2}, 3, 3); g.fillRect({cx + 7}, {D7 - 2}, 3, 3);
                g.fillStyle(0x6b4a2e); g.fillRect({cx - 11}, {D7 - 20}, 22, 15);
                g.fillStyle(0xb58a5a); g.fillRect({cx - 10}, {D7 - 19}, 20, 13);
                g.fillStyle(0xd8c49a); g.fillRect({cx - 10}, {D7 - 15}, 20, 2);
                g.setDepth(s.player.depth - 0.01); }})()""")
        parts = []
        for l in range(L, R, STRIP):
            parts.append((l, strip(b, l, min(l + STRIP, R))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    img = Image.new("RGB", (R - L, BOT - TOP))
    for l, p in parts:
        img.paste(p, (l - L, 0))
    return img


def main():
    Z = 2
    shots = [(lab, shoot(mv, t, c)) for lab, mv, t, c in LAYOUTS]
    w, h = (R - L) * Z, (BOT - TOP) * Z
    sheet = Image.new("RGB", (w, (h + 34) * len(shots) + 16), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (lab, img) in enumerate(shots):
        y = i * (h + 34)
        d.text((4, y + 4), lab, fill=(0, 0, 0))
        sheet.paste(img.resize((w, h), Image.NEAREST), (0, y + 18))
        for m in range(int(A) + 1, int(B)):
            x = (int(X(m)) - L) * Z
            d.line([(x, y + 18 + h), (x, y + 18 + h + 6)], fill=(0, 0, 0), width=2)
            d.text((x + 2, y + 18 + h + 4), str(m), fill=(0, 0, 0))
    sheet.save(OUT / "r31-layouts.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
