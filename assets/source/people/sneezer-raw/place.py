"""The tries of the guest under the hood dryer in the salon as the game shows it, today's dryer hidden, her beside him.
    python assets/source/people/sneezer-raw/place.py      (docs/part-11-round-3/deck11/sz-place.png)"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.append(str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
X, F, S = pt.exact_x, pt.floor_y(11), "window.__ship"
OUT = ROOT / "docs/part-11-round-3/deck11"
NAMES = {1: "11DI", 2: "11DJ", 3: "11DK"}


def cut(p):
    """Off the green: what the edge reaches through green, and every enclosed pixel of the ground's own green."""
    im = Image.open(p).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, _ = px[x, y]
            if g > 120 and g - r > 110 and g - b > 70:
                px[x, y] = (0, 0, 0, 0)
    return im


def base():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None); b.wait(1)
        b.eval(f"{S}.spawnAt({{x: {X(64.6)}, y: {F}, route: 'inside'}})")
        b.advance(1.0, draw=False)
        n = b.eval(f"""(() => {{ const s = {S}; let n = 0; const go = l => l.forEach(o => {{ if (o.list) go(o.list);
            if (String(o.frame?.name ?? '').startsWith('hood-dryer')) {{ o.setVisible(false); n++; }} }}); go(s.children.list);
            s.player.setFlipX(true); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(61.4)}, {F - 52}); return n; }})()""")
        b.advance(0.2, draw=False)
        print("hidden:", n)
        return walk.snap(b).convert("RGBA"), b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()


if __name__ == "__main__":
    im, v = base()
    im.save(HERE / "salon.png"); print(im.size, v)
    x, y = round(X(62.3) - 22 - 26 - v[0]), round(F - 88 - v[1])
    f = ImageFont.truetype("arialbd.ttf", 22)
    rows = []
    for i, name in NAMES.items():
        c = im.copy(); c.alpha_composite(cut(HERE / f"gen/sit-{i}.png"), (x, y))
        r = c.crop((80, int(F - v[1]) - 104, 480, int(F - v[1]) + 16)).resize((1200, 360), 0).convert("RGB")
        ImageDraw.Draw(r).text((12, 8), name, font=f, fill="#8a1f1f"); rows.append(r)
        if i == 1:
            c.resize((960, 540), 0).convert("RGB").save(OUT / "sz-view-11DI.png")
    o = Image.new("RGB", (1200, 360 * 3 + 8)); [o.paste(r, (0, i * 364)) for i, r in enumerate(rows)]
    o.save(OUT / "sz-place.png")
