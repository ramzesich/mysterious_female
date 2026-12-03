"""Row 83's cafe laid out (2026-12-03), on the game's own picture of it (`tools/walk.py strip 6 62 76 --name r83`):
the user on the second rough, "If he ends up sitting at the printer desk, then the plant has to be removed, and the
printer desk spaced evenly with the other desks", then "Now I can see that all the desks have to be moved left somewhat.
To make more space near the checkpoint". Above: the printer desk at the PC desks' pitch (72.15 m), the fern gone, 4.5 px
to the crew door. Below: every desk, chair, the girl and the printer desk 29 px forward, so that the room left at each
end is the same: 33 px from the forward chair to the cafe's forward wall (62 today), 33.5 from the printer desk to the
crew door. Then "Now, move all of the desks closer together a little bit. Centered": the stations (a chair and its desk;
the printer's desk, where his chair stops) 84 px apart, not 96, the four centred between the cafe's forward wall (x 3554)
and the crew door (3962.5): 51 px free at each end; the chairs at x 3618, 3702, 3786 (and his at the printer, 3870), the
desks 26 px aft of each. 3x, into r83-layout.png.

    python docs/part-11-round-3/deck6/r83_layout.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import walk  # noqa: E402

OUT = Path(__file__).resolve().parent
FLOOR, M0, SHIFT = walk.TOP, 62, 29


def main():
    base = Image.open(walk.OUT / "r83-strip.png").convert("RGB")
    x0 = walk.x_of(M0)
    wall = base.getpixel((walk.x_of(64.8) - x0, FLOOR - 70))
    D = ImageDraw.Draw(base)
    px0 = 3901 - x0
    piece = base.crop((px0 - 15, FLOOR - 50, px0 + 15, FLOOR))
    D.rectangle((px0 - 16, FLOOR - 50, walk.x_of(72.06) - x0 + 14, FLOOR - 1), fill=wall)
    base.paste(piece, (walk.x_of(72.15) - x0 - 15, FLOOR - 50))
    even = base.copy()
    lo, hi = 3600 - x0, 3960 - x0
    band = base.crop((lo, FLOOR - 62, hi, FLOOR))
    D.rectangle((lo, FLOOR - 62, hi - 1, FLOOR - 1), fill=wall)
    base.paste(band, (lo - SHIFT, FLOOR - 62))
    # (Each station cut out of the even picture and laid at its new place: chair - 14 to desk + 16.)
    tight = even.copy()
    T = ImageDraw.Draw(tight)
    T.rectangle((3600 - x0, FLOOR - 62, 3960 - x0, FLOOR - 1), fill=wall)
    for old, new in ((3629, 3618), (3725, 3702), (3821, 3786), (3917, 3870)):
        st = even.crop((old - 14 - x0, FLOOR - 62, old + 26 + 16 - x0, FLOOR))
        tight.paste(st, (new - 14 - x0, FLOOR - 62))
    a = round((68.8 - M0) * 48) - 240
    rows = [("the printer desk at the PC desks' pitch, the fern gone (4.5 px to the door)", even),
            (f"every desk {SHIFT} px forward: 33 px free at each end", base),
            ("closer together, centred: 84 px apart, 51 px free at each end", tight)]
    Z, ch = 3, 110
    out = Image.new("RGB", (480 * Z, len(rows) * (ch * Z + 16)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for k, (label, im) in enumerate(rows):
        c = im.crop((a, FLOOR - ch + 6, a + 480, FLOOR + 6))
        out.paste(c.resize((480 * Z, ch * Z), Image.NEAREST), (0, k * (ch * Z + 16) + 14))
        d.text((4, k * (ch * Z + 16) + 1), label, fill=(0, 0, 0))
    out.save(OUT / "r83-layout.png")


if __name__ == "__main__":
    main()
