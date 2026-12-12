"""Row 73's holiday granny (OS) previewed on her spot: deck 9's atrium gallery, 82 to 91 m, from the renderer (she out
of sight). Each frame as the people's build makes it (on the palette, shrunk 0.9 by the canvas), her wheels' lowest row
1 px under the floor as walkers stand. Her lap 83 to 89.5 m: drive east, turn (her rotations), drive west; then the brake
(her dash reaction) and the bite, each at the lap's middle. Into docs/part-11-round-3/deck9/r73-*.gif and strips.

    python docs/part-11-round-3/deck9/r73_preview.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from build_people import shrunk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets/source/people/scooter-raw"
RAW = SRC / "raw"
S = "window.__ship"
D9 = floor_y(9)
A0, Z0 = 82.0, 91.0
LAP = (83.0, 89.5)
SCALE = 0.9
SPEED = 30  # px a second
Z = 2


def load(p, flip=False):
    fr = shrunk(palettize(Image.open(p).convert("RGBA")), SCALE, canvas=True)
    return fr.transpose(Image.FLIP_LEFT_RIGHT) if flip else fr


def background():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(95)}, y: {D9}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        L, R = int(X(A0)), int(X(Z0))
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D9 - 72}); }})()")
        b.advance(0.5, draw=False)
        img = walk.snap(b)
        b.eval(f"{S}.deckFronts.forEach(f => f.gfx.setVisible(false))")
        bare = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print("errors:", b.eval("window.__errors || []"))
        L, R = int(X(A0)), int(X(Z0))
        box = (L - int(v[0]), D9 - 90 - int(v[1]), R - int(v[0]), D9 + 6 - int(v[1]))
        return img.crop(box).convert("RGBA"), bare.crop(box).convert("RGBA")
    finally:
        b.close()


RAIL_H, GLASS = 22, (0x8f, 0xd3, 0xff)


def railing(t, lit):
    """The gallery's railing over whoever stands behind it, as the ship scene draws it (`buildSidewalk`, its depth
    over people's): the handrail and the posts copied from the shot with it, the glass 22% over the rest."""
    top, bot = 90 - RAIL_H, 90
    a, l = t.load(), lit.load()
    posts = [x for x in range(t.width) if l[x, top + 10][:3] == (0xb0, 0x8a, 0x2e)]
    for y in range(top, bot + 1):
        for x in range(t.width):
            if y < top + 2 or x in posts:
                a[x, y] = l[x, y]
            else:
                r, g, b_, _ = a[x, y]
                a[x, y] = tuple(round(c * 0.78 + k * 0.22) for c, k in zip((r, g, b_), GLASS)) + (255,)
    return t


def main():
    lit, bg = background()
    L = int(X(A0))
    probe = load(SRC / "pad/east.png")
    bottom = probe.getbbox()[3]  # her wheels' lowest row + 1 in the shrunk canvas
    floor = 90  # the floor line's row in bg

    def put(t, fr, x):
        t.alpha_composite(fr, (int(round(x - L - fr.width / 2)), floor + 1 - bottom))
        railing(t, lit)

    drive = [load(RAW / f"drive1/{i:02d}.png") for i in range(8)]
    turn = [load(SRC / f"pad/{d}.png") for d in ("east", "south-east", "south", "south-west")] + [load(SRC / "pad/east.png", True)]
    frames, durs = [], []
    a, z = X(LAP[0]), X(LAP[1])
    for way in (1, -1):
        x, i = (a, 0) if way == 1 else (z, 0)
        while (x < z) if way == 1 else (x > a):
            t = bg.copy()
            fr = drive[i % 8] if way == 1 else drive[i % 8].transpose(Image.FLIP_LEFT_RIGHT)
            put(t, fr, x)
            frames.append(t); durs.append(100)
            x += way * SPEED * 0.1; i += 1
        seq = turn if way == 1 else list(reversed(turn))
        for fr in seq:
            t = bg.copy(); put(t, fr, z if way == 1 else a); frames.append(t); durs.append(160)
    big = [f.resize((f.width * Z, f.height * Z), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r73-lap.gif", save_all=True, append_images=big[1:], duration=durs, loop=0)
    mid = X(86.2)
    for name, files, ms in (("brake", [RAW / f"brake3/{i:02d}.png" for i in range(13)], 90),
                            ("bite", [RAW / f"bite1/{i:02d}.png" for i in range(9)], 300),
                            ("turn", None, 300)):
        fs = turn if files is None else [load(f) for f in files]
        crop = (int(mid - L - 70), 10, int(mid - L + 70), floor + 6)
        out = []
        for fr in fs:
            t = bg.copy(); put(t, fr, mid); out.append(t.crop(crop).resize(((crop[2] - crop[0]) * 3, (crop[3] - crop[1]) * 3), Image.NEAREST))
        out[0].save(OUT / f"r73-{name}.gif", save_all=True, append_images=out[1:] + [out[-1]] * 4, duration=ms, loop=0)
        row = Image.new("RGB", (out[0].width * len(out), out[0].height))
        for k, o in enumerate(out):
            row.paste(o.convert("RGB"), (k * o.width, 0))
        row.save(OUT / f"r73-{name}.png")
    still = bg.copy(); put(still, drive[0], X(85.0))
    still.resize((still.width * Z, still.height * Z), Image.NEAREST).convert("RGB").save(OUT / "r73-preview.png")
    print(len(frames), "lap frames")


if __name__ == "__main__":
    main()
