"""The spa's reception redecorated, tried in the running game (nothing placed), washed 20% as it is: now, 11DW, 11DX, 11DY: spa-mock.png; the sauna
without its word: sauna-mock.png.  python spa_mock.py [bench]"""
import base64, io, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11); T = ROOT / "assets/source/ship/spa-reception/tries"
BENCH = sys.argv[1] if len(sys.argv) > 1 else "bench-2"
WALL = (0xE9, 0xDF, 0xCC)


def piece(name, top=0):
    im = Image.open(T / f"{name}.png").convert("RGBA").crop((0, top, 999, 80)); im = im.crop((0, 0, *Image.open(T / f"{name}.png").size)) if not top else im
    im = im.crop(im.getbbox()); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a > 127 and max(r, g, b) < 62: r, g, b = 46, 34, 47
            px[x, y] = tuple(round(c * .8 + w * .2) for c, w in zip((r, g, b), WALL)) + (255,) if a > 127 else (0, 0, 0, 0)
    f = io.BytesIO(); im.save(f, "png"); return im.size, "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


ART = {n: piece(n) for n in ("desk-1", "drinks-4", "towels-1", "picture-1", BENCH, "planter-pale", "planter-sage")}
ART["towels-bare"] = piece("towels-1", 27)                    # (its orchid off)
print({k: v[0] for k, v in ART.items()})
NOW = ["spa-desk-w20", "towel-shelf-w20", "spa-towels-w20", "painting-flowers-w20", "cucumber-water-w20", "bamboo-w20"]
# (piece, its middle in px, px up); the bowl's shift with a new desk
R = [("desk-1", 2183, 0), ("towels-bare", 2264, 0), ("drinks-4", 2337, 0)]
SETS = [("now", None, 0), ("11DZ: the container pale, as now", R + [("planter-pale", 2101, 0)], -14), ("11EA: the container green, as the furniture", R + [("planter-sage", 2101, 0)], -14)]
b = pt.Browser(stepped=True); pics = []
try:
    b.open("?reset&play&at=spa&did=bb1,bb2,bb3,bb4,bb5,horn,wedding,cake_done,party_chapel&cards=all", start=None); b.wait(0.5)
    for k, (_, u) in ART.items(): b.eval(f"{S}.textures.addBase64('try-{k}', {json.dumps(u)})")
    b.wait(0.3); b.teleport(pt.exact_x(34.42), Y); b.tap("right", 0.05); b.wait(1.6)
    for name, things, bowl in SETS:
        if things:
            keep = ["painting-flowers-w20"]
            b.eval(f"""(() => {{ const s = {S}, L = s.worldLayer; (window.__tries || []).forEach(o => o.destroy()); window.__tries = [];
                for (const o of L.list) if ({json.dumps(NOW)}.includes(o.frame?.name) && o.x > 2060 && o.x < 2400) {{ o.setVisible({json.dumps(keep)}.includes(o.frame.name)); if (o.frame.name === 'painting-flowers-w20') {{ o.x = 2264; o.y = {Y} - 62; }} }}
                for (const [k, x, up] of {json.dumps(things)}) {{ const i = s.add.image(x - Math.floor(s.textures.get('try-' + k).getSourceImage().width / 2), {Y} - up, 'try-' + k).setOrigin(0, 1).setDepth(3.1); L.add(i); window.__tries.push(i); }}
                for (const o of L.list) if ((o.frame?.name === 'fruit-bowl-green-w20' || o.texture?.key === 'tangerine' || o.texture?.key === 'dot') && o.x > 2150 && o.x < 2210) {{ o.__x ??= o.x; o.__y ??= o.y; o.x = o.__x + {bowl}; o.y = o.__y - {11 if bowl else 0}; }} }})()""")
        b.wait(0.1); pics.append((name, walk.snap(b).convert("RGB")))
    b.teleport(pt.exact_x(49.2), Y); b.tap("right", 0.05); b.wait(1.6); one = walk.snap(b).convert("RGB")
    b.eval(f"{S}.worldLayer.list.filter(o => o.text === 'SAUNA').forEach(o => o.setVisible(false))"); b.wait(0.1); two = walk.snap(b).convert("RGB")
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
F = ImageFont.truetype("arialbd.ttf", 22)


def sheet(ps, box, path, cols=1):
    w, h = (box[2] - box[0]) * 3, (box[3] - box[1]) * 3; rows = -(-len(ps) // cols); o = Image.new("RGB", (cols * w + 6 * (cols - 1), rows * h + 6 * (rows - 1)))
    for k, (t, p) in enumerate(ps):
        p = p.crop(box).resize((w, h), 0); d = ImageDraw.Draw(p); d.rectangle((0, 0, d.textlength(t, font=F) + 16, 32), fill="white"); d.text((8, 3), t, fill="black", font=F); o.paste(p, (k % cols * (w + 6), k // cols * (h + 6)))
    o.save(path)


pics[0][1].save(HERE / "spa-full.png")
sheet(pics, (140, 40, 480, 178), HERE / "spa-mock-2.png")
sheet([("now", one), ("without the word", two)], (60, 40, 400, 178), HERE / "sauna-mock.png")
