"""Row 31's second layout (2026-12-06, the user after playing: "put the carton further to the middle, and move the lady
further to the forward end of this shop. Things can just be swapped around"): Tradewinds (deck 7, 171.5 to 186.5 m) as
it is now, and with the shopper's group (the perfume display, she, the jewellery counter) swapped to the forward end,
the shelves and the liquor aft of it, the carton (its built picture, 44 x 23) in the shop's middle at 179.0 m, the till,
the sunglasses, the basket with its tangerine and the handbags spread aft of it. Made in the test browser only (the
map's props, the shopper and the tangerine moved as the JSON is parsed, the carton moved in the page). She at 186.5 m.
Into docs/part-11-round-3/deck7/r31-layout2.png (2x).

    python docs/part-11-round-3/deck7/r31_layout2.py"""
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
M = f"{S}.world.movers.find(m => m.def?.id === 'haz_carton_7')"
A, B = 171.5, 186.5
L, R = int(X(A)), int(X(B))
TOP, BOT = D7 - 100, D7 + 8
STRIP = 7 * 48
# prop frame prefix: (now m, new m)
PROPS = {"perfume-display": (176.6, 173.0), "jewellery-counter": (178.2, 174.6), "liquor-shelf": (175.4, 175.9),
         "shop-shelves": (173.6, 177.3), "till": (179.6, 180.5), "sunglasses-stand": (180.9, 181.6),
         "shop-basket": (182.0, 182.7), "handbag-shelf": (183.0, 183.8)}
SHOPPER, TAN, CARTON = 173.8, 182.71, 179.0


def strip(b, l, r):
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(l + r) // 2}, {D7 - 60}); }})()")
    b.advance(0.4, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(l - v[0]), int(TOP - v[1]), int(r - v[0]), int(BOT - v[1])))


def shoot(new):
    b = pt.Browser(stepped=True)
    try:
        if new:
            mv = {k: [round(X(a)), round(X(c))] for k, (a, c) in PROPS.items()}
            b.send("Page.addScriptToEvaluateOnNewDocument", source=f"""(() => {{ const parse = JSON.parse; const MV = {json.dumps(mv)};
                JSON.parse = function (...args) {{ const r = parse.apply(this, args);
                    try {{
                        for (const layer of (r && r.layers) || []) for (const o of layer.objects || []) {{
                            if (o.type !== 'prop' || o.y !== {D7}) continue;
                            const f = (o.properties || []).find(p => p.name === 'frame');
                            if (!f) continue;
                            for (const [k, [a, c]] of Object.entries(MV))
                                if (f.value.startsWith(k + '-') && Math.abs(o.x - a) <= 1) {{ o.x = c; window.__moved = (window.__moved || 0) + 1; }}
                        }}
                        if (r && r.ents) for (const e of r.ents) {{
                            if (e.id === 'tan_7_tradewinds') e.x = {round(X(TAN))};
                            if (e.id === 'amb_shopper') e.x = {round(X(SHOPPER))};
                        }}
                    }} catch (e) {{}}
                    return r; }}; }})();""")
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        print("moved:", b.eval("window.__moved || 0"))
        b.eval(f"{S}.spawnAt({{x: {X(185.6)}, y: {D7}}})")
        pt.wait(1.0)
        if new:
            b.eval(f"(m => {{ m.x = m.img.x = m.zone.x = {round(X(CARTON))}; m.zone.body.updateFromGameObject(); }})({M})")
        parts = [(l, strip(b, l, min(l + STRIP, R))) for l in range(L, R, STRIP)]
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    img = Image.new("RGB", (R - L, BOT - TOP))
    for l, p in parts:
        img.paste(p, (l - L, 0))
    return img


def main():
    Z = 2
    shots = [("now", shoot(False)), ("swapped: her group forward, the carton in the middle (179.0 m)", shoot(True))]
    w, h = (R - L) * Z, (BOT - TOP) * Z
    sheet = Image.new("RGB", (w, (h + 34) * len(shots)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (lab, img) in enumerate(shots):
        y = i * (h + 34)
        d.text((4, y + 4), lab, fill=(0, 0, 0))
        sheet.paste(img.resize((w, h), Image.NEAREST), (0, y + 18))
        for m in range(int(A) + 1, int(B) + 1):
            x = (int(X(m)) - L) * Z
            d.line([(x, y + 18 + h), (x, y + 18 + h + 6)], fill=(0, 0, 0), width=2)
            d.text((x + 2, y + 18 + h + 4), str(m), fill=(0, 0, 0))
    sheet.save(OUT / "r31-layout2.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
