"""Step 3's preview: the things approved as ideas (35 to 41; the user, 2026-11-29: "all"), their art laid into the running
game at their places, nothing of it in the data. Run from the repo's root:   python docs/part-11-round-3/step3_preview.py
Into docs/part-11-round-3/step3-preview.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from build_ship_map import floor_y  # noqa: E402
from playtest import exact_x  # noqa: E402

HERE = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
T = ROOT / "assets/source/things/tries/step3"
P = ROOT / "assets/source/people/tries-step3"
TMP = HERE / "step3-preview-parts"
WALL = (0xe9, 0xdf, 0xcc)


def cut(src, name, flip=False, box=None, wash=0.0):
    """A try cut to what is drawn (`box`: only these columns of it), turned, washed toward the corridor wall."""
    TMP.mkdir(exist_ok=True)
    im = Image.open(src).convert("RGBA")
    if box:
        im = im.crop((box[0], 0, box[1], im.height))
    im = im.crop(im.getbbox())
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if wash:
        w = Image.new("RGBA", im.size, WALL + (255,))
        w.putalpha(im.getchannel("A"))
        im = Image.blend(im, w, wash)
    im.save(TMP / f"{name}.png")
    return TMP / f"{name}.png"


def shot(b, deck, m):
    b.teleport(exact_x(m), floor_y(deck))
    b.wait(1.3)
    pt.wait_js(b, f"({W}.story.flashOf ?? []).every(q => !q || !q.at || q.at - {S}.time.now > 1500)", 8)
    img = walk.snap(b)
    cam = walk.js(b, f"{S}.cameras.main.worldView.y")
    y0 = int(round(floor_y(deck) - cam)) - 112
    return img.crop((0, y0, 480, y0 + 128))


def put(b, path, deck, m, depth="props", dy=0):
    walk.add_picture(b, path, deck, m - 8 / 48, dy=dy, depth=depth, key="preview:" + Path(path).stem)


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&at=atrium-floor", start=None)
        b.wait(1.0)
        b.eval(f"{S}.scareContact = () => null")
        # 35: he paces (in her way: full colour), she books (her back to us: washed as the place, 20%), the clerk behind
        # the desk (washed).
        put(b, cut(P / "pacer-east.png", "pacer"), 5, 136.6)
        put(b, cut(P / "wife-north.png", "wife", wash=0.2), 5, 139.55)
        # (Behind the desk: under the decor's depth, which is the desk's. The lectern the generator drew him is cut off.)
        put(b, cut(P / "clerk-east.png", "clerk", flip=True, box=(0, 36), wash=0.2), 5, 140.55, depth="s.DEPTH.decor - 0.1")
        shots.append(("35. Restaurant Reservations: he paces with his phone (135.2 to 138.6 m), she books, a clerk behind the desk", shot(b, 5, 137.6)))
        put(b, cut(T / "bottle.png", "bottle"), 5, 162.0)
        shots.append(("36, R1. La Cucina: a wine bottle rolls with the ship", shot(b, 5, 160.2)))
        b.eval("(window.__previews || []).forEach(o => o.destroy()); window.__previews = [];")
        put(b, cut(T / "cheese.png", "cheese"), 5, 162.0)
        shots.append(("36, R2. La Cucina: a small wheel of parmesan rolls with the ship", shot(b, 5, 160.2)))
        # 37: the swan's puddle, drawn as the game draws water on a floor (a mock: the floor's face, a rim, glints).
        x, y = exact_x(177.3), floor_y(5)
        b.eval(f"""(() => {{ const s = {S}, g = s.add.graphics().setDepth(s.DEPTH.props + 0.2);
            g.fillStyle(0x4d9be6, 0.5).fillEllipse({x}, {y} + 2, 34, 5); g.fillStyle(0x8fd3ff, 0.75).fillEllipse({x}, {y} + 2, 30, 3);
            g.fillStyle(0xffffff, 0.9).fillRect({x} - 9, {y} + 1, 4, 1).fillRect({x} + 5, {y} + 2, 3, 1);
            s.world.add([g]); (window.__previews ??= []).push(g); }})()""")
        shots.append(("37. The Seven Seas: the ice swan's puddle (a mock of the drawing)", shot(b, 5, 177.0)))
        put(b, cut(T / "linen.png", "linen"), 5, 195.2)
        shots.append(("38. The aft lobby: table linen on a dolly", shot(b, 5, 196.6)))
        put(b, cut(T / "water.png", "water"), 4, 84.6)
        put(b, cut(T / "bags.png", "bags"), 4, 78.3)
        shots.append(("40, 41. Deck 4: bags for the porter by the lift (78.3 m), water for the cabins (84.6 m)", shot(b, 4, 81.4)))
        print(b.errors[-2:])
    finally:
        b.close()
    out = Image.new("RGB", (480 * 2 + 6, 3 * 142), (20, 20, 28))
    d = ImageDraw.Draw(out)
    for i, (label, im) in enumerate(shots):
        x, y = (i % 2) * 486, (i // 2) * 142
        d.text((x + 3, y + 1), label[:80], fill=(255, 255, 0))
        out.paste(im, (x, y + 13))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save(HERE / "step3-preview.png")
    print(HERE / "step3-preview.png", out.size)


if __name__ == "__main__":
    main()
