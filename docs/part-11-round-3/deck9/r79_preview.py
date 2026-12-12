"""Row 79's occupied balcony (2026-12-12): the card-playing couple (try B, `assets/source/things/tries/balc-cards/try-b.png`)
brought to the game's size as the things' build brings the breakfast couple (its box cropped, 46 px tall by box resampling,
alpha on or off, the palette), then stood in the running game on deck 9's balcony 107.1 to 109.7 m as `Occupied` stands
it (the unit's middle + 3, its depth), with the doors' sign on both partitions and the rule's plant there hidden; she on
the balcony forward of it. Into docs/part-11-round-3/deck9/r79-preview.png (and r79-cards-46.png, the picture alone).

    python docs/part-11-round-3/deck9/r79_preview.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
X0, X1 = 5625, 5750            # the balcony's partitions (the first balcony's 3625 + 16 units of 125 px)


def game_size(path, h=46):
    img = Image.open(path).convert("RGBA")
    img = img.crop(img.getbbox())
    w = max(1, round(img.width * h / img.height))
    img = img.resize((w, h), Image.BOX)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255 if a >= 128 else 0)
    return palettize(img)


def main():
    pic = game_size(ROOT / "assets/source/things/tries/balc-cards/try-b.png")
    pic.save(OUT / "r79-cards-46.png")
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X0 - 50}, y: {D9}, route: 'promenade'}})")
        b.wait(1.2)
        mid = (X0 + X1) / 2 + 3
        walk.add_picture(b, OUT / "r79-cards-46.png", 9, (mid - 480) / 48, depth="s.DEPTH.exterior + 0.12")
        b.eval(f"""(() => {{ const s = {S};
            const all = []; const dig = l => l.forEach(o => {{ all.push(o); if (o.list) dig(o.list); }}); dig(s.children.list);
            all.filter(o => o.frame && /plant|towel/.test(o.frame.name) && o.x > {X0} && o.x < {X1} && Math.abs(o.y - {D9}) < 40)
                .forEach(o => o.setVisible(false));
            for (const x of [{X0 + 3}, {X1 + 3}]) s.world.add([s.add.image(x, {D9 - 76}, 'dnd-hanger').setOrigin(0.5, 0).setDepth(s.DEPTH.player + 0.32)]);
        }})()""")
        L, R = X0 - 250, X1 + 120
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({(L + R) // 2}, {D9 - 60}); }})()")
        b.advance(0.5, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        shot = img.crop((int(L - v[0]), int(D9 - 130 - v[1]), int(R - v[0]), int(D9 + 10 - v[1])))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    big = shot.resize((shot.width * Z, shot.height * Z), Image.NEAREST)
    near = shot.crop((X0 - L - 4, 40, X1 - L + 8, shot.height)).resize(((X1 - X0 + 12) * 6, (shot.height - 40) * 6), Image.NEAREST)
    out = Image.new("RGB", (max(big.width, near.width), big.height + near.height + 8), (40, 40, 40))
    out.paste(big, (0, 0))
    out.paste(near, (0, big.height + 8))
    out.save(OUT / "r79-preview.png")
    print(OUT / "r79-preview.png")


if __name__ == "__main__":
    main()
