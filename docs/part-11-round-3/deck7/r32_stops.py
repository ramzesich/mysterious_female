"""Row 32: where the waiter stands to serve, FT and FU side by side (2026-12-07), from the approved pictures, no
generations. FT: at the forward table his back view mirrored (the tray over the empty aft chair), at the aft table he
stands at the wife's chair's forward arm (the tray over the open floor). FU: at each table's middle, the tray (with its
hand and glasses) behind the sitters. Into r32-stops.png (3x).

    python docs/part-11-round-3/deck7/r32_stops.py"""
from PIL import Image, ImageDraw

import r32_rough as r
import r32_sit_tries as st

RAW = r.ROOT / "assets/source/people/magnums-raw"
BACK = Image.open(RAW / "waiter/back-b.png").convert("RGBA")
TABLE = st.t.trim(Image.open(st.t.T / "table-b.png").convert("RGBA"))
CHAIR = st.t.trim(Image.open(st.t.T / "chair-b.png").convert("RGBA"))
LAMP = Image.open(r.ROOT / "assets/source/ship/magnums-group/old-deco-lamp.png").convert("RGBA")
OFF = (TABLE.width + CHAIR.width) // 2 - 5
TRAY = 22                                   # the back view's columns left of this: the tray, the glasses, the hand


def lay(f, im, cx):
    f.alpha_composite(im, (cx - 32, r.FLOOR - im.getbbox()[3] + 1))


def sitters(f):
    for name, (m, side) in st.SEATS.items():
        f.alpha_composite(Image.open(RAW / "sip" / name / "0.png").convert("RGBA"), (r.x(m) + (OFF if side else -OFF) - 32, r.FLOOR - 64))


def tables(f):
    for m in (121.2, 125.6):
        f.alpha_composite(TABLE, (r.x(m) - TABLE.width // 2, r.FLOOR - TABLE.height))
        f.alpha_composite(LAMP, (r.x(m) - LAMP.width // 2, r.FLOOR - TABLE.height + 4 - LAMP.height + 1))


def ft():
    f = st.scene(None)
    sitters(f)
    tables(f)
    lay(f, BACK.transpose(Image.FLIP_LEFT_RIGHT), r.x(121.2))
    lay(f, BACK, r.x(125.6) - OFF - CHAIR.width // 2 - 6)
    return f


def fu():
    f = st.scene(None)
    body, tray = BACK.copy(), BACK.copy()
    body.paste((0, 0, 0, 0), (0, 0, TRAY, 64))
    tray.paste((0, 0, 0, 0), (TRAY, 0, 64, 64))
    bottom = BACK.getbbox()[3]
    for m in (121.2, 125.6):
        f.alpha_composite(tray, (r.x(m) - 32, r.FLOOR - bottom + 1))
    sitters(f)
    tables(f)
    for m in (121.2, 125.6):
        f.alpha_composite(body, (r.x(m) - 32, r.FLOOR - bottom + 1))
    return f


def fu_front(aside=5):
    """FU as the user has it (2026-12-07: "the tray position has to be fixed, he should be in front of them always"): all
    of him in front, `aside` px aft of each table's middle, his tray 3 px or more clear of every head in every frame."""
    f = st.scene(None)
    sitters(f)
    tables(f)
    for m in (121.2, 125.6):
        lay(f, BACK, r.x(m) + aside)
    return f


def main():
    im = fu_front().crop((r.x(119.0), 30, r.x(128.0), r.FLOOR + 6)).convert("RGB")
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(r.HERE / "r32-stops-front.png")
    rows = [(n, g().crop((r.x(119.0), 30, r.x(128.0), r.FLOOR + 6)).convert("RGB")) for n, g in (("FT", ft), ("FU", fu))]
    w, h = rows[0][1].size
    sheet = Image.new("RGB", (w * 3, 2 * (h * 3 + 22)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(rows):
        y = i * (h * 3 + 22)
        d.text((4, y + 5), n, fill=(0, 0, 0))
        sheet.paste(im.resize((w * 3, h * 3), Image.NEAREST), (0, y + 20))
    sheet.save(r.HERE / "r32-stops.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
