"""The whole salon with its new stations, the man under the dryer (11DJ) and the tries of the client, the old pieces hidden.
    python assets/source/people/sneezer-raw/salon.py [shoot]     (docs/part-11-round-3/deck11/sz-salon.png)"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))
import place as P  # noqa: E402
from PIL import Image, ImageChops, ImageDraw, ImageFont  # noqa: E402
X, F, S = P.X, P.F, P.S
WALL = (222, 230, 214)
SHIP = (233, 223, 204)        # (what the ship's props and people are washed toward: src/highlight.js, tools/build_ship_art.py)
OLD = ("hood-dryer", "salon-mirror", "salon-chair", "salon-client", "manicure-table")


def shoot():
    b = P.pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None); b.wait(1)
        b.eval(f"{S}.spawnAt({{x: {X(61.1)}, y: {F}, route: 'inside'}})")
        b.advance(1.0, draw=False)
        n = b.eval(f"""(() => {{ const s = {S}, old = {list(OLD)}; let n = []; const go = l => l.forEach(o => {{ if (o.list) go(o.list);
            const f = String(o.frame?.name ?? ''); if (old.some(k => f.startsWith(k))) {{ o.setVisible(false); n.push(f); }} }}); go(s.children.list);
            const p = s.world.people.byId.amb_stylist; p.x = {X(59.08)}; p.sprite.x = p.x;
            s.player.setFlipX(false); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(60.6)}, {F - 52}); return n; }})()""")
        b.advance(0.2, draw=False)
        print(n)
        P.walk.snap(b).convert("RGB").save(HERE / "salon-bare2.png")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)"); print(v)
        (HERE / "salon-view2.txt").write_text(f"{v[0]} {v[1]}", encoding="utf8")
    finally:
        b.close()


def wash(im, k):
    # (the near blacks to the ship's own ink first, as every sheet's are on the palette)
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and r + g + b < 127 and max(r, g, b) < 58:
                px[x, y] = (46, 34, 47, 255)
    w = Image.new("RGBA", im.size, SHIP + (255,)); w.putalpha(im.getchannel("A"))
    return Image.blend(im, w, k)


def client(i, e):
    """The client alone: what differs from the empty station, its largest piece with its holes."""
    a, b = (P.cut(HERE / f"gen/{n}.png") for n in (f"station-{i}", f"empty-{e}"))
    d = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).convert("L").point(lambda v: 255 if v > 26 else 0)
    o = Image.new("RGBA", a.size); o.paste(a, (0, 0), d)
    return o


STILL = lambda n: Image.open(HERE / f"still/{n}.png")


def man():
    im = P.cut(HERE / "gen/sit-2.png"); px = im.load()
    for y in range(33, 96):
        for x in range(96):
            r, g, b, a = px[x, y]
            if a and g - max(r, b) > 18 and not (45 <= x <= 52 and 36 <= y <= 43):
                px[x, y] = (46, 34, 47, 255)
    return im


def table(n):
    """The manicure table off the green, the ground's tint on its edges taken to grey (its own mint is never so strong)."""
    im = P.cut(HERE / f"gen/nails-{n}.png"); px = im.load()
    for y in range(64):
        for x in range(96):
            r, g, b, a = px[x, y]
            if a and (g - r > 55 or (g - max(r, b) > 14 and not (47 <= x <= 67 and y >= 33))):
                k = (r + b) // 2; px[x, y] = (k, k, k, 255)
    return im


def scene(nails, k=.2):
    v = [float(t) for t in (HERE / "salon-view2.txt").read_text().split()]
    im = Image.open(HERE / "salon-bare2.png").convert("RGBA"); full = im.copy()
    fy = round(F - 88 - v[1])
    put = lambda p, m, col, up=0: im.alpha_composite(p, (round(X(m) - col - v[0]), fy + up))
    for m, who in ((57.0, "chair"), (59.9, "client")):
        put(wash(STILL("table"), k), m, 60)
        put(wash(STILL(who), k), m, 60)
    put(wash(table(nails), k), 64.0, 47, 32)
    put(wash(man(), k), 62.3, 48)
    # (the stylist again over the station's edge: his own column as the game drew it)
    x0, x1 = round(X(58.55) - v[0]), round(X(59.5) - v[0])
    for x in range(x0, x1):
        for y in range(fy + 10, fy + 88):
            c = full.getpixel((x, y))[:3]
            if min(sum(abs(c[k] - w[k]) for k in range(3)) for w in (WALL, (212, 221, 203), full.getpixel((x0 - 1, y))[:3])) > 34:
                im.putpixel((x, y), c + (255,))
    return im


if __name__ == "__main__":
    if "shoot" in sys.argv:
        shoot()
    f = ImageFont.truetype("arialbd.ttf", 22); rows = []
    im = scene(1); im.resize((960, 540), 0).convert("RGB").save(P.OUT / "sz-salon3-view.png")
    old = Image.open(P.OUT / "sz-salon2-11DO.png").resize((480, 270), 0)
    for p, name in ((old, "before"), (im, "now, all 20%")):
        r = p.convert("RGB").crop((10, 84, 480, 196)).resize((1410, 336), 0); ImageDraw.Draw(r).text((12, 8), name, font=f, fill="#8a1f1f"); rows.append(r)
    o = Image.new("RGB", (1410, 676)); [o.paste(r, (0, 340 * k)) for k, r in enumerate(rows)]; o.save(P.OUT / "sz-salon3.png")
