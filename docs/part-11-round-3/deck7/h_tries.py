"""Row H's three materials (2026-12-06; the user, "Show me all three, I will choose"): each generated try
(`assets/source/things/hammock/tries/`) laid at the walkway's forward end as CW hangs it: its forward ring on an eye bolt
in the end wall (100 m), its aft ring on a strap from the ceiling; its lowest row 20 px over the floor. The place shot
from the renderer twice (as it is, and with a magenta panel at the hammock's depth: what covers the panel is in front of
it, the walkway's railing), she out of the picture (alpha 0); a fourth tile with her beside the first. Strap, bolt by rule
(flat by nature). Into docs/part-11-round-3/deck7/h-tries.png (3x).

    python docs/part-11-round-3/deck7/h_tries.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
TRIES = ROOT / "assets" / "source" / "things" / "hammock" / "tries"
S = "window.__ship"
L, R = int(X(98.5)), int(X(105.0))
TOP, BOT = D7 - 140, D7 + 6
WALL = int(X(100.0))          # the recess's forward end
HANG = D7 - 128               # the recess's ceiling (deck 8's underside)
LOW = 20                      # the bed's lowest row over the floor


def shots():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(102.4)}, y: {D7}, route: 'walkway'}})")
        pt.wait(1.0)
        def snap():
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
            b.advance(0.4, draw=False)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            return walk.snap(b).crop((int(L - v[0]), int(TOP - v[1]), int(R - v[0]), int(BOT - v[1]))).convert("RGBA")
        her = snap()
        b.eval(f"{S}.player.setAlpha(0)")
        bare = snap()
        b.eval(f"""(() => {{ const s = {S}, w = s.world;
            const g = s.add.rectangle({L}, {TOP}, {R - L}, {BOT - TOP}, 0xff00ff).setOrigin(0).setDepth(w.depthFor('walkway') - 0.01);
            w.add([g]); }})()""")
        mag = snap().convert("RGB")
        print("errors:", b.eval("window.__errors || []"))
        return bare, mag, her
    finally:
        b.close()


def lay(base, mag, name, herpic=None):
    t = base.copy()
    layer = Image.new("RGBA", t.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    h = Image.open(TRIES / f"{name}.png").convert("RGBA")
    a = h.getchannel("A")
    x0, y0, x1, y1 = a.getbbox()
    px, py = WALL + 2 - x0 - L, (D7 - LOW) - y1 - TOP      # its left end on the wall, its bed's foot LOW px up
    # the rings: the top row's leftmost and rightmost opaque px
    top = [(x, y) for y in range(y0, y0 + 4) for x in range(x0, x1) if a.getpixel((x, y))]
    fx = min(top)[0] + px; ax = max(top)[0] + px; ry = y0 + px * 0 + py
    d.rectangle([WALL - L - 1, ry - 1, WALL - L + 2, ry + 1], fill=(120, 128, 136, 255))          # the eye bolt
    d.rectangle([ax, HANG - TOP, ax + 1, ry], fill=(74, 84, 98, 255))                              # the strap
    d.rectangle([ax - 2, HANG - TOP, ax + 3, HANG - TOP + 1], fill=(160, 168, 176, 255))           # its plate
    layer.alpha_composite(h, (px, py))
    t.alpha_composite(layer)
    if herpic is not None:
        hp = herpic.copy()
        m = Image.new("L", t.size, 0)
        for y in range(t.height):
            for x in range(t.width):
                if herpic.getpixel((x, y)) != base.getpixel((x, y)):
                    m.putpixel((x, y), 255)
        t.paste(hp, (0, 0), m)
    # what covers the magenta panel is in front of the hammock: paste the place back there
    front = Image.new("L", t.size, 0)
    mp = mag.load()
    for y in range(t.height):
        for x in range(t.width):
            if mp[x, y] != (255, 0, 255):
                front.putpixel((x, y), 255)
    if herpic is not None:
        front = Image.composite(Image.new("L", t.size, 0), front, m)   # she is in front of the railing's gaps anyway
        t.paste(herpic, (0, 0), front)
    else:
        t.paste(base, (0, 0), front)
    return t


def main():
    bare, mag, her = shots()
    names = [("cy-striped", "CY striped canvas"), ("cz-rope", "CZ rope net"), ("da-olive", "DA olive canvas")]
    tiles = [(lay(bare, mag, n), tag) for n, tag in names]
    tiles.append((lay(bare, mag, "cy-striped", her), "CY with her at 102.4 m, for scale"))
    Z = 3
    w, h = bare.width * Z, bare.height * Z
    sheet = Image.new("RGB", (w * 2 + 10, (h + 16) * 2), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (t, tag) in enumerate(tiles):
        x, y = (k % 2) * (w + 10), (k // 2) * (h + 16)
        sheet.paste(t.convert("RGB").resize((w, h), Image.NEAREST), (x, y))
        d.text((x + 3, y + h + 2), tag, fill=(0, 0, 0))
    sheet.save(OUT / "h-tries.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
