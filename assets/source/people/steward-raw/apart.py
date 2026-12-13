"""Him apart from the trolley (the user, 2026-12-13, of the preview: "visual glitches on some of the frames in the area between her and
the cart": the generator's trolley was redrawn a little in every frame). Out of `../steward/tug`, `tugwalk` and `wheel` as made
(`pair/`) the trolley goes; the game draws its one trolley (`thing:steward-trolley-bare`) under his hands. Each frame is moved so
that the trolley it was made with stands where the game's does; `tug`'s heaves (px the trolley gives) are printed."""
import shutil
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; MAN = HERE.parent / "steward"
from unsack import rail      # noqa: E402
world = Image.open(HERE.parents[1] / "things/steward-trolley-bare.png").convert("RGBA")
X0 = 57 - 21 + 8 - 1         # (the rail's first column in his 80 px frame, the trolley at rest)
near = lambda a, b, t: a[3] and b[3] and max(abs(a[i] - b[i]) for i in range(3)) < t
skin = lambda q: q[3] and q[0] > 90 and q[0] - q[2] > 40
sheet = Image.new("RGB", (80 * 10, 240), (236, 226, 204))
every = {}
for clip, n in (("tug", 8), ("tugwalk", 8), ("wheel", 10)):
    (HERE / "pair" / clip).mkdir(parents=True, exist_ok=True); frames = every[clip] = []
    for k in range(n):
        src = HERE / "pair" / clip / f"{k}.png"
        if not src.exists(): shutil.copy(MAN / clip / f"{k}.png", src)
        im = Image.open(src).convert("RGBA"); _, x0, _ = rail(im); frames.append((im, x0))
# The trolley's near side as it is with no shoe at it, from its rail's first column: its wheel (the walks' frames: most of them).
def usual(dx, y):
    c = {}
    for im, x0 in every["tugwalk"] + every["wheel"]:
        q = im.getpixel((x0 + dx, y)); q = tuple(v // 12 for v in q); c[q] = c.get(q, 0) + 1
    q = max(c, key=c.get); return tuple(v * 12 + 6 for v in q[:3]) + (255 if q[3] else 0,)
for r, (clip, frames) in enumerate(every.items()):
    gives = []
    for k, (im, x0) in enumerate(frames):
        him = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
        hand = max(x for y in range(24, 40) for x in range(x0) if skin(im.getpixel((x, y))))
        for y in range(80):
            for x in range(min(80, x0 + 9)):
                q = im.getpixel((x, y))
                if not q[3]: continue
                if y < 62: keep = x <= (hand + 1 if 22 < y < 42 else x0 - 2)
                else: keep = x < x0 - 6 or (x < x0 + 2 and y > 70 and not near(q, usual(x - x0, y), 34))
                if keep: him.putpixel((x, y), q)
        # (Only what hangs together with him.)
        seen, best = set(), set()
        for s in ((x, y) for y in range(80) for x in range(80)):
            if s in seen or not him.getpixel(s)[3]: continue
            part, todo = {s}, [s]
            while todo:
                x, y = todo.pop()
                for p in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    if 0 <= p[0] < 80 and 0 <= p[1] < 80 and p not in part and him.getpixel(p)[3]: part.add(p); todo.append(p)
            seen |= part
            if len(part) > len(best): best = part
        out = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); d = X0 - x0
        for x, y in best:
            if 0 <= x + d < 80: out.putpixel((x + d, y), him.getpixel((x, y)))
        out.save(MAN / clip / f"{k}.png"); gives.append(d)
        show = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); show.alpha_composite(world, (57 - 21 - 1 + 0, 80 - world.height)); show.alpha_composite(out)
        sheet.paste(show, (k * 80, r * 80), show)
    print(clip, gives)
sheet.resize((2400, 720), Image.NEAREST).save(HERE / "apart.png")
