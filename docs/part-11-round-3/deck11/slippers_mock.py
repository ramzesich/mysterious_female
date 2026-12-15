"""The slippers under the two bathrobes by the sauna, tried in the running game (nothing placed), washed 20% as they are: now, 11EB, 11EC, 11ED: slippers-mock.png."""
import base64, io, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11); T = ROOT / "assets/source/ship/spa-slippers/tries"; WALL = (0xE9, 0xDF, 0xCC)


def piece(name):
    im = Image.open(T / f"{name}.png").convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = tuple(round(c * .8 + w * .2) for c, w in zip((r, g, b), WALL)) + (255,)
    f = io.BytesIO(); im.save(f, "png"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


b = pt.Browser(stepped=True); near, far = [], []
try:
    b.open("?reset&play&at=spa&did=bb1,bb2,bb3,bb4,bb5,horn,wedding,cake_done,party_chapel&cards=all", start=None); b.wait(0.5)
    for k in ("eb", "ec", "ed"): b.eval(f"{S}.textures.addBase64('try-{k}', {json.dumps(piece(k))})")
    b.wait(0.3); print(b.eval(f"{S}.worldLayer.list.filter(o => /slippers|bathrobe/.test(o.frame?.name || '')).map(o => [o.frame.name, o.x, o.y, o.originX, o.depth])"))
    for m, got in ((46.2, near), (54.8, far)):
        b.teleport(pt.exact_x(m), Y); b.tap("right" if m < 50 else "left", 0.05); b.wait(1.6)
        for name, k in (("now", None), ("11EB", "eb"), ("11EC", "ec"), ("11ED", "ed")):
            b.eval(f"""(() => {{ const s = {S}, L = s.worldLayer; (window.__tries || []).forEach(o => o.destroy()); window.__tries = []; const k = {json.dumps(k)};
                for (const o of L.list.filter(o => /^spa-slippers/.test(o.frame?.name || ''))) {{ o.setVisible(!k); if (!k) continue;
                    const w = s.textures.get('try-' + k).getSourceImage().width, mid = o.x + o.width * (.5 - o.originX);
                    const i = s.add.image(Math.round(mid - w / 2), {Y}, 'try-' + k).setOrigin(0, 1).setDepth(o.depth); L.add(i); window.__tries.push(i); }} }})()""")
            b.wait(0.05); got.append((name, walk.snap(b).convert("RGB")))
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
for n, g in (("near", near), ("far", far)): g[0][1].save(HERE / f"slippers-{n}-full.png"); g[2][1].save(HERE / f"slippers-{n}-full-ec.png")
F = ImageFont.truetype("arialbd.ttf", 22); TAG = {"now": "now", "11EB": "11EB: side on, in a line", "11EC": "11EC: side on, one ahead", "11ED": "11ED: stood against the wall"}


def sheet(g, box, path, z, cols):
    w, h = (box[2] - box[0]) * z, (box[3] - box[1]) * z; rows = -(-len(g) // cols); o = Image.new("RGB", (cols * w + 6 * (cols - 1), rows * h + 6 * (rows - 1)))
    for k, (n, p) in enumerate(g):
        p = p.crop(box).resize((w, h), 0); d = ImageDraw.Draw(p); d.rectangle((0, 0, d.textlength(TAG[n], font=F) + 16, 32), fill="white"); d.text((8, 3), TAG[n], fill="black", font=F); o.paste(p, (k % cols * (w + 6), k // cols * (h + 6)))
    o.save(path)


sheet(near, (225, 90, 330, 172), HERE / "slippers-mock.png", 7, 2)
sheet(far, (140, 80, 265, 172), HERE / "slippers-mock-far.png", 5, 2)
