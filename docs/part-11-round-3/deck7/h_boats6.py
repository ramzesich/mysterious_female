"""Row H (2026-12-06): the walkway's forward end with the red lifeboat (100.8 m) and the rescue boat (113.0 m) moved
aft by d m, and the column between them (112.2 m) with them, kept in their gap. Made in the test browser only: the
loaded map's promenade object edited in Phaser's cache and the scene restarted (the map files untouched). 98 to 126 m,
shot in strips inside the camera's view and joined, she at 101 m. Into docs/part-11-round-3/deck7/h-boats-<d>.png (2x)
and h-boats.png (all, 1x).

    python docs/part-11-round-3/deck7/h_boats.py 0 2 3 4"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
A, B = 98.0, 126.0
L, R = int(X(A)), int(X(B))
TOP, BOT = D6 - 290, D6 + 8
STRIP = 7 * 48


def strip(b, l, r):
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(l + r) // 2}, {D6 - 140}); }})()")
    b.advance(0.4, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(l - v[0]), int(TOP - v[1]), int(r - v[0]), int(BOT - v[1])))


def shoot(d):
    b = pt.Browser(stepped=True)
    try:
        if d:
            dx = round(d * 48)
            b.send("Page.addScriptToEvaluateOnNewDocument", source=f"""(() => {{ const parse = JSON.parse;
                JSON.parse = function (...args) {{ const r = parse.apply(this, args);
                    try {{ for (const layer of (r && r.layers) || []) for (const o of layer.objects || []) {{
                        const P = n => (o.properties || []).find(p => p.name === n);
                        const boats = P('boats'), cols = P('columns');
                        if (!boats || !cols) continue;
                        boats.value = boats.value.split(',').map((t, i) => {{ const f = t.split(':'); if (i < 2) f[0] = String(Number(f[0]) + {dx}); return f.join(':'); }}).join(',');
                        cols.value = cols.value.split(',').map((t, i) => i === 0 ? String(Number(t) + {dx}) : t).join(',');
                        window.__moved = boats.value.split(',').slice(0, 2).join(' ') + ' | ' + cols.value.split(',')[0];
                    }} }} catch (e) {{}}
                    return r; }}; }})();""")
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        print(d, "->", b.eval("window.__moved || 'not moved'"))
        b.eval(f"window.__ship.spawnAt({{x: {X(101.0)}, y: {D6}, route: 'promenade'}})")
        pt.wait(1.0)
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


def marks(img, Z):
    w, h = img.width * Z, img.height * Z
    sheet = img.resize((w, h), Image.NEAREST)
    d = ImageDraw.Draw(sheet)
    for m in range(int(A) + 1, int(B)):
        x = (int(X(m)) - L) * Z
        d.line([(x, h - 6), (x, h)], fill=(255, 255, 255), width=1)
        d.text((x + 2, h - 16), str(m), fill=(255, 255, 255))
    return sheet


def main():
    shots = []
    for a in sys.argv[1:]:
        d = float(a)
        img = shoot(d)
        marks(img, 2).save(OUT / f"h-boats6-{a}.png")
        shots.append((a, img))
    w, h = R - L, BOT - TOP
    sheet = Image.new("RGB", (w, len(shots) * (h + 14)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for k, (a, img) in enumerate(shots):
        sheet.paste(marks(img, 1), (0, k * (h + 14)))
        dr.text((3, k * (h + 14) + h + 1), "as built" if a == "0" else f"both boats and the column {a} m aft", fill=(0, 0, 0))
    sheet.save(OUT / "h-boats6.png")


if __name__ == "__main__":
    main()
