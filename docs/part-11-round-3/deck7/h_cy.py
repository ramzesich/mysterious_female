"""Row H, CY placed (2026-12-06; the user: "CY, but the forward end must be obscured by the hull's outer wall. It is
fixed inside the walkway, it cannot be fixed to the outer wall"): the cleaned try (`assets/source/things/hammock/cy.png`)
with its forward ring 12 px forward of the recess's edge (100.17 m), inside, where the hull's outer wall is drawn over
it (the place's own pixels there: what the game's copy of the plating would show); its aft ring on a strap from the
ceiling; its lowest row 20 px over the floor; the walkway's railing in front (the magenta panel). Into
docs/part-11-round-3/deck7/h-cy.png (3x: alone and with her beside it; and 1x).

    python docs/part-11-round-3/deck7/h_cy.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

import h_tries as H  # noqa: E402
from playtest import D7  # noqa: E402

OUT = Path(__file__).resolve().parent
PIC = ROOT / "assets" / "source" / "things" / "hammock" / "cy.png"
EDGE = 80                      # the recess's forward edge in the shot (x 4808, 100.17 m): the outer wall forward of it
INSIDE = 12                    # px of the hammock's forward end behind the wall
RINGS = ((10, 8), (149, 8))    # the rods' top ends in the picture


def lay(bare, mag, her=None):
    t = bare.copy()
    h = Image.open(PIC).convert("RGBA")
    a = h.getchannel("A")
    y1 = a.getbbox()[3]
    px, py = EDGE - INSIDE - RINGS[0][0], (D7 - H.LOW) - y1 - H.TOP
    layer = Image.new("RGBA", t.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ax, ry = RINGS[1][0] + px, RINGS[1][1] + py
    d.rectangle([ax, H.HANG - H.TOP, ax + 1, ry], fill=(74, 84, 98, 255))                 # the strap
    d.rectangle([ax - 2, H.HANG - H.TOP, ax + 3, H.HANG - H.TOP + 1], fill=(160, 168, 176, 255))  # its plate
    layer.alpha_composite(h, (px, py))
    t.alpha_composite(layer)
    mp = mag.load()
    front = Image.new("L", t.size, 0)
    for y in range(t.height):
        for x in range(t.width):
            if mp[x, y] != (255, 0, 255) or x < EDGE:
                front.putpixel((x, y), 255)
    src = bare
    if her is not None:
        m = Image.new("L", t.size, 0)
        for y in range(t.height):
            for x in range(t.width):
                if her.getpixel((x, y)) != bare.getpixel((x, y)):
                    m.putpixel((x, y), 255)
        t.paste(her, (0, 0), m)
        src = her
    t.paste(src, (0, 0), front)
    return t


def main():
    bare, mag, her = H.shots()
    a, b = lay(bare, mag), lay(bare, mag, her)
    Z = 3
    w, h = a.width * Z, a.height * Z
    sheet = Image.new("RGB", (w * 2 + 10 + a.width, h), (255, 255, 255))
    sheet.paste(a.convert("RGB").resize((w, h), Image.NEAREST), (0, 0))
    sheet.paste(b.convert("RGB").resize((w, h), Image.NEAREST), (w + 10, 0))
    sheet.paste(b.convert("RGB"), (2 * w + 10, h - a.height))
    sheet.save(OUT / "h-cy.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
