"""Row 31's three tries (2026-12-06): each carton on its cart trimmed to its bounds, in the DL layout of Tradewinds
(the sunglasses, the basket with its tangerine and the handbags moved forward; the carton at 184.0 m, its lowest row on
the floor), from the renderer, she at 182.9 m beside it for scale; and each alone at 6x beside her standing frame.
Into docs/part-11-round-3/deck7/r31-tries.png.

    python docs/part-11-round-3/deck7/r31_tries.py"""
import base64
import io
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
TRIES = ROOT / "assets" / "source" / "things" / "tries" / "duty-carton"
S = "window.__ship"
A, B = 179.0, 186.5
L, R = int(X(A)), int(X(B))
TOP, BOT = D7 - 80, D7 + 6
MOVES = {"sunglasses-stand": (181.0, 180.9), "shop-basket": (182.2, 182.0), "handbag-shelf": (183.6, 183.0)}
TAN, CARTON = 182.01, 184.0
TRY = (sys.argv[1:] or ["abc"])[0]


def pics():
    out = {}
    for t in TRY:
        im = Image.open(TRIES / f"try-{t}.png").convert("RGBA")
        out[t] = im.crop(im.getbbox())
    return out


def shoot(b, key, im):
    buf = io.BytesIO()
    im.save(buf, "PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    cx = round(X(CARTON))
    b.eval(f"""new Promise(res => {{ const s = {S};
        if (window.__cart) window.__cart.destroy();
        const k = 'try-{key}';
        const put = () => {{ window.__cart = s.add.image({cx}, {D7}, k).setOrigin(0.5, 1).setDepth(s.player.depth - 0.01); res(1); }};
        if (s.textures.exists(k)) return put();
        s.textures.once('addtexture-' + k, put); s.textures.addBase64(k, 'data:image/png;base64,{b64}'); }})""")
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 40}); }})()")
    b.advance(0.4, draw=False)
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(L - v[0]), int(TOP - v[1]), int(R - v[0]), int(BOT - v[1]))).convert("RGB")


def main():
    P = pics()
    b = pt.Browser(stepped=True)
    try:
        mv = {k: [round(X(a)), round(X(c))] for k, (a, c) in MOVES.items()}
        b.send("Page.addScriptToEvaluateOnNewDocument", source=f"""(() => {{ const parse = JSON.parse; const MV = {json.dumps(mv)};
            JSON.parse = function (...args) {{ const r = parse.apply(this, args);
                try {{
                    for (const layer of (r && r.layers) || []) for (const o of layer.objects || []) {{
                        if (o.type !== 'prop') continue;
                        const f = (o.properties || []).find(p => p.name === 'frame');
                        if (!f) continue;
                        for (const [k, [a, c]] of Object.entries(MV))
                            if (f.value.startsWith(k + '-') && Math.abs(o.x - a) <= 1) o.x = c;
                    }}
                    if (r && r.ents) for (const e of r.ents) if (e.id === 'tan_7_tradewinds') e.x = {round(X(TAN))};
                }} catch (e) {{}}
                return r; }}; }})();""")
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(182.9) - 6}, y: {D7}}})")
        pt.wait(1.0)
        shots = {t: shoot(b, t, P[t]) for t in TRY}
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    her = Image.open(ROOT / "assets" / "sprites" / "her.png").convert("RGBA").crop((0, 0, 84, 84))
    her = her.crop(her.getbbox())
    Z, z = 3, 6
    w, h = (R - L) * Z, (BOT - TOP) * Z
    rowh = max(h, her.height * z) + 24
    sheet = Image.new("RGB", (w + 40 + 3 * 40 * z, rowh * 3), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(TRY):
        y = i * rowh
        im = P[t]
        d.text((4, y + 4), f"{t.upper()}  {im.width} x {im.height} px", fill=(0, 0, 0))
        sheet.paste(shots[t].resize((w, h), Image.NEAREST), (0, y + 18))
        x0 = w + 40
        g = Image.new("RGBA", ((her.width + im.width + 8) * z, her.height * z), (235, 230, 215, 255))
        hh = her.resize((her.width * z, her.height * z), Image.NEAREST)
        g.alpha_composite(hh, (0, 0))
        ii = im.resize((im.width * z, im.height * z), Image.NEAREST)
        g.alpha_composite(ii, ((her.width + 8) * z, g.height - ii.height))
        sheet.paste(g.convert("RGB"), (x0, y + 18))
    sheet.save(OUT / ("r31-tries.png" if TRY == "abc" else f"r31-tries-{TRY}.png"))
    print(sheet.size)


if __name__ == "__main__":
    main()
