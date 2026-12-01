"""The guitarist's cable, three looks to choose from (the user, 2026-12-01: "The guitarist and the solo look good. The
cable isn't really"): drawn on the floor's face as if seen a little from above (as the wet patches are), not on its
line. A: a 2 px black cable with a lit top edge, lying in two lazy loops; B: the same coiled in two rings by his feet;
C: a generated cable (things/tries/deck6/cable.png). Each from his guitar's jack down to the floor and on to the amp,
at the game's px and enlarged 4x. Into docs/part-11-round-3/deck6/cable-looks.png.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

import deck6_preview as P6  # noqa: E402

T = P6.TRIES
HIM, AMP = 144.6, 144.95
BLACK, LIT, PLUG = (24, 22, 28), (92, 90, 104), (200, 204, 210)


def scene():
    base = P6.strip("deck6-inside-strip.png")
    px = lambda m: P6.px(m, 117)
    P6.putw(base, P6.load(T / "aud-wine.png"), px(146.05), 20, low=-2, flip=True)
    P6.putw(base, P6.trim(P6.load(ROOT / "assets/source/things/tries/deck6/amp.png")), px(AMP), 20)
    P6.put(base, P6.clip("guitar-play")[0], px(HIM), flip=True)
    return base, px


def jack(px):
    """Where the cable leaves his guitar (its body's lower end, facing forward) and where it reaches the amp."""
    return (px(HIM) + 3, P6.FLOOR - 25), (px(AMP) - 9, P6.FLOOR - 4)


def look_a(img, px):
    d = ImageDraw.Draw(img)
    (jx, jy), (ax, ay) = jack(px)
    d.line((jx, jy, jx - 2, P6.FLOOR + 2), fill=BLACK, width=2)
    a, b = px(144.05), ax
    pts = []
    for k in range(41):                    # from his feet forward in a loop, back under him and on to the amp
        u = k / 40
        x = jx - 2 + (a - jx + 2) * math.sin(u * math.pi) + (b - jx + 2) * max(0, u - 0.5) * 2
        y = P6.FLOOR + 3 + 2 * math.sin(u * math.pi * 3)
        pts.append((x, y))
    d.line(pts, fill=BLACK, width=2)
    d.line([(x, y - 1) for x, y in pts], fill=LIT, width=1)
    d.line((b, P6.FLOOR + 3, ax + 1, ay), fill=BLACK, width=2)
    d.rectangle((ax, ay - 1, ax + 2, ay), fill=PLUG)


def look_b(img, px):
    d = ImageDraw.Draw(img)
    (jx, jy), (ax, ay) = jack(px)
    d.line((jx, jy, jx - 2, P6.FLOOR + 2), fill=BLACK, width=2)
    for cx, w in ((px(144.25), 18), (px(144.42), 14)):
        d.ellipse((cx - w / 2, P6.FLOOR, cx + w / 2, P6.FLOOR + 6), outline=BLACK, width=2)
        d.arc((cx - w / 2, P6.FLOOR - 1, cx + w / 2, P6.FLOOR + 5), 200, 340, fill=LIT, width=1)
    d.line((jx - 2, P6.FLOOR + 3, ax + 1, ay), fill=BLACK, width=2)
    d.rectangle((ax, ay - 1, ax + 2, ay), fill=PLUG)


def look_c(img, px):
    p = ROOT / "assets/source/things/tries/deck6/cable.png"
    if not p.exists():
        return
    c = P6.trim(P6.load(p))
    (jx, jy), (ax, ay) = jack(px)
    img.alpha_composite(c, (int(px(144.5) - c.width / 2), P6.FLOOR + 5 - c.height))
    ImageDraw.Draw(img).line((jx, jy, jx - 2, P6.FLOOR - 1), fill=BLACK, width=2)


def main():
    tiles = []
    for name, f in (("A loose loops", look_a), ("B coiled by his feet", look_b), ("C generated", look_c), ("as it was", None)):
        img, px = scene()
        if f:
            f(img, px)
        else:
            d = ImageDraw.Draw(img)
            pts = [(px(144.05) + (px(144.95) - px(144.05)) * k / 24, P6.FLOOR - 1 - round(2 * abs(math.sin(k / 24 * math.pi * 1.5)))) for k in range(25)]
            d.line(pts, fill=(28, 26, 30), width=1)
        a = int(px(144.5)) - 60
        t = img.crop((a, P6.FLOOR - 70, a + 120, P6.FLOOR + 14)).convert("RGB").resize((480, 336), Image.NEAREST)
        ImageDraw.Draw(t).text((6, 4), name, fill=(255, 255, 0))
        tiles.append(t)
    out = Image.new("RGB", (480 * 2 + 6, 336 * 2 + 6), (20, 20, 28))
    for i, t in enumerate(tiles):
        out.paste(t, ((i % 2) * 486, (i // 2) * 342))
    out.save(P6.OUT / "cable-looks.png")
    print(P6.OUT / "cable-looks.png")


if __name__ == "__main__":
    main()
