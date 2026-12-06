"""Row 32: try B's chair and table with the old brass lamp stood in the middle of the table's top (the user,
2026-12-06: "Keep the lamp. Move it to stand in the middle of the table's surface"): its foot's lowest row on the
top's middle row (row 4 of the table, whose top is rows 1 to 5). Into r32-lamp.png.

    python docs/part-11-round-3/deck7/r32_lamp.py"""
from PIL import Image

import r32_rough as r
import r32_tries as t

MID = 4
RAISE = 8


def main():
    chair = t.trim(Image.open(t.T / "chair-b.png").convert("RGBA"))
    table = t.trim(Image.open(t.T / "table-b.png").convert("RGBA"))
    lamp = Image.open(r.ROOT / "assets/source/ship/magnums-group/old-deco-lamp.png").convert("RGBA")
    f = t.bare()
    # (The paintings over the tables hung 8 px higher, the user, 2026-12-06, "Yes": the lampshades clear them.)
    for m in (121.2, 125.6):
        x0, x1 = r.x(m) - 24, r.x(m) + 24
        wall = f.crop((x0, 40, x1, 41))     # (under the ceiling lamp, over the painting)
        # (The painting's rows: those that differ from the wall's above 84, where the wall's own stripes change.)
        rows = [y for y in range(40, 84) if any(f.getpixel((x, y)) != wall.getpixel((x - x0, 0)) for x in range(x0, x1))]
        y0, y1 = rows[0], rows[-1] + 1
        pic = f.crop((x0, y0, x1, y1))
        for y in range(y0, y1):
            f.paste(wall, (x0, y))
        f.paste(pic, (x0, y0 - RAISE))
    for m, s in ((121.2, ("aud_gent", None)), (125.6, ("aud_lady", "aud_popcorn"))):
        t.group(f, m, chair, table, s)
        top = r.FLOOR - table.height
        f.alpha_composite(lamp, (r.x(m) - lamp.width // 2, top + MID - lamp.height + 1))
    f.alpha_composite(t.HER, (r.x(123.4) - 42, r.FLOOR - 84 + 1))
    c = f.crop((r.x(119.0), 40, r.x(128.0), r.FLOOR + 6)).convert("RGB")
    c.resize((c.width * 3, c.height * 3), Image.NEAREST).save(r.HERE / "r32-lamp.png")
    print("lamp top over the floor:", table.height - MID - 1 + lamp.height)


if __name__ == "__main__":
    main()
