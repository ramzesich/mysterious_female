"""Row 32's sitters, the tries in place (2026-12-06): each inpainted chair-with-sitter laid where its chair stands
(the source's chair pixels are the chair's own), the furniture as approved (paintings 8 px higher), her standing
between the groups. Two rows, try A (seed 5) and try B (seed 19), at 3x; and each try alone at 6x.
Into r32-sit-tries.png.

    python docs/part-11-round-3/deck7/r32_sit_tries.py"""
from PIL import Image, ImageDraw

import r32_rough as r
import r32_tries as t
import r32_lamp as lp

RAW = r.ROOT / "assets/source/people/magnums-raw/tries"
SEATS = {"gentleman": (121.2, 0), "wife": (125.6, 0), "husband": (125.6, 1)}


def scene(k):
    chair = t.trim(Image.open(t.T / "chair-b.png").convert("RGBA"))
    table = t.trim(Image.open(t.T / "table-b.png").convert("RGBA"))
    lamp = Image.open(r.ROOT / "assets/source/ship/magnums-group/old-deco-lamp.png").convert("RGBA")
    f = t.bare()
    for m in (121.2, 125.6):
        x0, x1 = r.x(m) - 24, r.x(m) + 24
        wall = f.crop((x0, 40, x1, 41))
        rows = [y for y in range(40, 84) if any(f.getpixel((x, y)) != wall.getpixel((x - x0, 0)) for x in range(x0, x1))]
        pic = f.crop((x0, rows[0], x1, rows[-1] + 1))
        for y in range(rows[0], rows[-1] + 1):
            f.paste(wall, (x0, y))
        f.paste(pic, (x0, rows[0] - lp.RAISE))
        t.group(f, m, chair, table, (None, None))
    off = (table.width + chair.width) // 2 - 5
    for name, (m, side) in (SEATS.items() if k else ()):
        im = Image.open(RAW / f"{name}-{k}.png").convert("RGBA")
        cx = r.x(m) + (off if side else -off)
        f.alpha_composite(im, (cx - 32, r.FLOOR - 64))
    for m in (121.2, 125.6):
        f.alpha_composite(t.trim(table), (r.x(m) - table.width // 2, r.FLOOR - table.height))
        f.alpha_composite(lamp, (r.x(m) - lamp.width // 2, r.FLOOR - table.height + lp.MID - lamp.height + 1))
    f.alpha_composite(t.HER, (r.x(123.4) - 42, r.FLOOR - 84 + 1))
    return f


def main():
    rows = []
    for k in ("a", "b"):
        c = scene(k).crop((r.x(119.0), 30, r.x(128.0), r.FLOOR + 6)).convert("RGB")
        rows.append(c.resize((c.width * 3, c.height * 3), Image.NEAREST))
    alone = Image.new("RGB", (6 * 64 * 6 + 50, 64 * 6), (88, 56, 40))
    i = 0
    for name in SEATS:
        for k in ("a", "b"):
            im = Image.open(RAW / f"{name}-{k}.png").convert("RGBA")
            big = im.resize((384, 384), Image.NEAREST)
            alone.paste(big, (i * 394, 0), big)
            i += 1
    alone = alone.resize((alone.width // 2, alone.height // 2), Image.NEAREST)
    W = max(rows[0].width, alone.width)
    sheet = Image.new("RGB", (W, sum(x.height + 20 for x in rows) + alone.height + 20), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for k, im in zip("AB", rows):
        d.text((4, y + 4), f"try {k}", fill=(0, 0, 0))
        sheet.paste(im, (0, y + 18))
        y += im.height + 20
    d.text((4, y + 4), "alone, 3x: gentleman A, B, wife A, B, husband A, B", fill=(0, 0, 0))
    sheet.paste(alone, (0, y + 18))
    sheet.save(r.HERE / "r32-sit-tries.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
