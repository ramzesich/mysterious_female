"""Step 2b, in the running game (the user, 2026-11-29: "Let's take D. The rule is: they have to get the same wash as the
props in that same location as they are. Because it varies."): whoever is not in her way, before and after, at six
places whose props are washed differently; and the four tries of a fourth poster for the lady at the orchid ("hang
another picture for her to admire, right to the flower"). Run from the repo's root:

    python docs/part-11-round-3/step2b_look.py [wash] [posters]

Into docs/part-11-round-3/step2b-wash.png and poster4-tries.png."""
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
LINE = f"{W}.movers.find(m => m.def && m.def.id === 'haz_line_5')"
# (At the posters: the second and the fourth walking, in her way; the first and third at their posters.)
SET = f"""(() => {{ const q = {LINE}, t = {S}.time.now;
    q.people.forEach((p, i) => {{ p.lookUntil = i % 2 ? 0 : t + 600000; p.waitUntil = i % 2 ? t + 600000 : 0; p.x = i % 2 ? p.stop + 30 : p.stop; p.dir = -1; }}); }})()"""
SPOTS = [
    ("deck 5, the posters (props 20%): two walking, two at their posters", 5, 117.6, SET),
    # (She stands aft of the flash's spot, 88.4 to 90.2 m: in it the lamp's light is over the picture.)
    ("deck 5, the atrium (20%): the photographer and his two; the two strolling are in her way", 5, 91.4, ""),
    ("deck 8, the atrium (35%, as decks 8 and 9 are)", 8, 86.6, ""),
    ("deck 7, the casino (20%; the slot machines 12%)", 7, 159.2, ""),
    ("deck 6, the theatre (12%)", 6, 214.0, ""),
    ("deck 5, La Cucina (its props in their own colours: nobody is washed)", 5, 160.0, ""),
]
TRIES = ["sail", "mountains", "lighthouse", "aurora"]
SRC = ROOT / "assets/source/ship/poster-4/tries"
WALL = (0xe9, 0xdf, 0xcc)


def shot(b, deck, m):
    img = walk.snap(b)
    cam = walk.js(b, f"{S}.cameras.main.worldView.y")
    y0 = int(round(floor_y(deck) - cam)) - 112
    return img.crop((0, y0, 480, y0 + 128))


def wash():
    b = pt.Browser(stepped=True)
    rows = []
    try:
        b.open("?reset&play&at=atrium-floor", start=None)
        b.wait(1.0)
        b.eval(f"{S}.scareContact = () => null")
        for label, deck, m, js in SPOTS:
            b.teleport(exact_x(m), floor_y(deck))
            b.wait(1.2)
            pair = []
            for off in (True, False):
                b.eval(f"{S}.highlight.peopleOff = {'true' if off else 'false'}")
                for _ in range(3):
                    if js:
                        b.eval(js)
                    b.wait(0.25)
                if js:
                    b.eval(js)
                # (Not in a flash: the photographer's goes every 6 s whoever stands there, and lights the picture.)
                pt.wait_js(b, f"{W}.story.flashOf.every(q => !q || !q.at || q.at - {S}.time.now > 1500 && q.at - {S}.time.now < 4500)", 8)
                pair.append(shot(b, deck, m))
            rows.append((label, pair))
        print(b.errors[-2:])
    finally:
        b.close()
    out = Image.new("RGB", (480 * 2 + 6, len(rows) * 142), (20, 20, 28))
    d = ImageDraw.Draw(out)
    for i, (label, (before, after)) in enumerate(rows):
        y = i * 142
        d.text((3, y + 1), f"{i + 1}. {label}   (left: before; right: now)", fill=(255, 255, 0))
        out.paste(before, (0, y + 13))
        out.paste(after, (486, y + 13))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save(HERE / "step2b-wash.png")
    print(HERE / "step2b-wash.png", out.size)


def trimmed(name):
    """A try cut to the posters' 22 px: the white columns the generator left at its sides taken off, and washed as the
    wall's other posters are (20% toward the corridor wall)."""
    im = Image.open(SRC / f"{name}.png").convert("RGBA")
    px = im.load()
    white = lambda x: all(px[x, y][3] == 0 or min(px[x, y][:3]) > 225 for y in range(im.height))
    x0, x1 = 0, im.width
    while white(x0):
        x0 += 1
    while white(x1 - 1):
        x1 -= 1
    im = im.crop((x0, 0, x1, im.height))
    im.save(SRC / f"{name}-cut.png")
    w = Image.new("RGBA", im.size, WALL + (255,))
    w.putalpha(im.getchannel("A"))
    out = Image.blend(im, w, 0.2)
    out.save(SRC / f"{name}-w20.png")
    return im.size


def posters():
    for n in TRIES:
        print(n, trimmed(n))
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&at=atrium-floor", start=None)
        b.wait(1.0)
        b.eval(f"{S}.scareContact = () => null")
        b.teleport(exact_x(119.3), floor_y(5))
        b.wait(1.2)
        # (All four at their pictures, the fourth at the new one, 122.0 m.)
        hold = f"""(() => {{ const q = {LINE}, t = {S}.time.now;
            q.people.forEach((p, i) => {{ p.lookUntil = t + 600000; p.waitUntil = 0; p.x = i === 3 ? {exact_x(122.0)} : p.stop; }}); }})()"""
        for n in TRIES:
            b.eval("(window.__previews || []).forEach(o => o.destroy()); window.__previews = [];")
            walk.add_picture(b, SRC / f"{n}-w20.png", 5, 122.0 - 8 / 48, dy=46, key=f"preview:poster-{n}")
            for _ in range(3):
                b.eval(hold)
                b.wait(0.25)
            b.eval(hold)
            shots.append((n, shot(b, 5, 119.3)))
        print(b.errors[-2:])
    finally:
        b.close()
    out = Image.new("RGB", (480 * 2 + 6, 2 * 142), (20, 20, 28))
    d = ImageDraw.Draw(out)
    for i, (n, im) in enumerate(shots):
        x, y = (i % 2) * 486, (i // 2) * 142
        d.text((x + 3, y + 1), f"P{i + 1}. {n}", fill=(255, 255, 0))
        out.paste(im, (x, y + 13))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save(HERE / "poster4-tries.png")
    big = Image.new("RGB", (4 * 30 + 6, 36), WALL)
    for i, n in enumerate(TRIES):
        im = Image.open(SRC / f"{n}-cut.png")
        big.paste(im, (6 + 30 * i, 4), im)
    big.resize((big.width * 8, big.height * 8), Image.NEAREST).save(HERE / "poster4-tries-large.png")
    print(HERE / "poster4-tries.png", out.size)


if __name__ == "__main__":
    what = sys.argv[1:] or ["wash", "posters"]
    if "wash" in what:
        wash()
    if "posters" in what:
        posters()
