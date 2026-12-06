"""Row 23's three clips over the real spot (2026-12-06): Tradewinds' forward end from the renderer with the shopper
hidden, each clip's frames put on the palette (as the people's build does) and set where the build would set them (the
canvas centred on her place, its lowest row on her floor), 3x, at 8 frames a second. The jet's specks of spray taken out
(the game draws the puff), tap A's kick (frame 4) and tap B's smear (frame 1) left out. Into
docs/part-11-round-3/deck7/r23-clips.gif and r23-clips.png (every frame).

    python docs/part-11-round-3/deck7/r23_clips_gif.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets" / "source" / "people" / "shopper-raw" / "spray"
S = "window.__ship"
L, R = int(X(172.6)), int(X(176.2))
TOP = D7 - 84
CLIPS = {"jet-a": [1, 2, 3, 4, 5, 6, 7, 8], "wrist-a": [1, 2, 3, 4, 5, 6, 7, 8],
         "tap-a": [1, 2, 3, 5, 6, 7, 8], "tap-b": [2, 3, 4, 5, 6, 7, 8]}
if sys.argv[1:] == ["idle"]:          # her idle, old (no bottle) and new, looped as the game plays it (4 a second)
    CLIPS = {"old idle": [0, 1, 2, 3] * 2, "new idle": [0, 1, 2, 3] * 2}
HOLD = 0 if CLIPS.get("old idle") else 4                                 # the base picture shown this many frames between rounds


def unspeck(im):
    """Take out the generator's specks of spray: opaque bits of 12 px or fewer not joined to the figure."""
    px = im.load()
    seen, keep = set(), set()
    parts = []
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] and (x, y) not in seen:
                stack, part = [(x, y)], []
                seen.add((x, y))
                while stack:
                    a, b = stack.pop()
                    part.append((a, b))
                    for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= c < im.width and 0 <= d < im.height and (c, d) not in seen and px[c, d][3]:
                            seen.add((c, d))
                            stack.append((c, d))
                parts.append(part)
    for part in parts:
        if len(part) <= 12:
            for a, b in part:
                px[a, b] = (0, 0, 0, 0)
    return im


SPRAY = {(0xf1, 0x5c, 0xa1), (0xf0, 0x8b, 0xb6), (0x9a, 0x35, 0x31)}


def unspray(im):
    """The jet's own spray (frames 4 to 6): its pinks between her face and the bottle's cap (x 40 to 49), over her arm
    (rows to 20), where nothing else of hers is."""
    px = im.load()
    for y in range(21):
        for x in range(40, 50):
            if px[x, y][3] and px[x, y][:3] in SPRAY:
                px[x, y] = (0, 0, 0, 0)
    return im


def clean(name, im):
    return unspray(im) if name.startswith("jet") else im


def shot():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(178.5)}, y: {D7}}})")
        pt.wait(1.0)
        x = b.eval(f"(p => {{ p.sprite.setVisible(false); return p.sprite.x; }})({S}.world.people.byId.amb_shopper)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
        b.advance(0.4, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print("errors:", b.eval("window.__errors || []"))
        return img.crop((int(L - v[0]), int(TOP - v[1]), int(R - v[0]), int(D7 + 4 - v[1]))).convert("RGBA"), x
    finally:
        b.close()


def main():
    bg, sx = shot()
    Z = 3
    rows = {}
    for name, idx in CLIPS.items():
        people = ROOT / "assets" / "source" / "people"
        src = {"old idle": people / "shopper-raw" / "old" / "idle", "new idle": people / "shopper" / "idle"}.get(name, SRC / name)
        base = palettize(Image.open(src / "0.png").convert("RGBA"))
        frames = [base] * HOLD + [palettize(unspeck(clean(name, Image.open(src / f"{i}.png").convert("RGBA")))) for i in idx]
        out = []
        for f in frames:
            feet = f.getbbox()[3] - 1
            t = bg.copy()
            t.alpha_composite(f, (int(sx - 32 - L), int(D7 - 1 - feet - TOP)))
            out.append(t.convert("RGB").resize((bg.width * Z, bg.height * Z), Image.NEAREST))
        rows[name] = out
    n = max(len(v) for v in rows.values())
    w, h = bg.width * Z, bg.height * Z
    gif = []
    for k in range(n):
        g = Image.new("RGB", (w * len(rows) + 8 * len(rows), h + 16), (255, 255, 255))
        d = ImageDraw.Draw(g)
        for i, (name, fr) in enumerate(rows.items()):
            g.paste(fr[k % len(fr)], (i * (w + 8), 0))
            d.text((i * (w + 8) + 4, h + 3), name, fill=(0, 0, 0))
        gif.append(g)
    tag = "idle" if HOLD == 0 else "clips"
    gif[0].save(OUT / f"r23-{tag}.gif", save_all=True, append_images=gif[1:], duration=250 if HOLD == 0 else 120, loop=0)
    # Every frame, the clips one under the other, at 2x.
    Z2 = 2
    sheet = Image.new("RGB", (n * bg.width * Z2, len(rows) * bg.height * Z2), (255, 255, 255))
    for r, (name, fr) in enumerate(rows.items()):
        for k, f in enumerate(fr[max(0, HOLD - 1):]):
            sheet.paste(f.resize((bg.width * Z2, bg.height * Z2), Image.NEAREST), (k * bg.width * Z2, r * bg.height * Z2))
    sheet.save(OUT / f"r23-{tag}.png")
    print(n, "frames", sheet.size)


if __name__ == "__main__":
    main()
