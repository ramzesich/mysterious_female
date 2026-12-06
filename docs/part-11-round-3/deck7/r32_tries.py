"""Row 32's new club chair and marble table, the tries in place (2026-12-06): the two groups at 121.2 and 125.6 m
taken out of r32-bg1x.png (the wall's stripes run down from over them), each try pair laid as `around()` lays them,
the stand-in sitters in them, her beside. Into r32-tries.png.

    python docs/part-11-round-3/deck7/r32_tries.py"""
from pathlib import Path

from PIL import Image, ImageDraw

import r32_rough as r

T = r.ROOT / "assets/source/ship/magnums-group/tries"
HER = Image.open(r.ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))


def trim(im):
    return im.crop(im.getbbox())


def bare():
    bg = r.BG.copy()
    for m in (121.2, 125.6):
        x0, x1 = r.x(m) - 40, r.x(m) + 40
        wall = bg.crop((x0, 86, x1, 87))
        for y in range(87, r.FLOOR):
            bg.paste(wall, (x0, y))
    return bg.convert("RGBA")


def group(f, m, chair, table, sitters):
    cx = r.x(m)
    off = (table.width + chair.width) // 2 - 5
    for k, (dx, im) in enumerate(((-off, chair), (off, chair.transpose(Image.FLIP_LEFT_RIGHT)))):
        f.alpha_composite(im, (cx + dx - im.width // 2, r.FLOOR - im.height))
        if sitters[k] is not None:
            s, _ = r.unchair(r.cell(r.PPL[sitters[k]]["front"]))
            s = trim(s)
            seat = r.FLOOR - round(im.height * 0.30)          # the seat's top, about a third of the chair up
            f.alpha_composite(s, (cx + dx - s.width // 2, seat - s.height + 14))
            arm = im.width // 5                                # the arms again over the sitter
            for a0 in (0, im.width - arm):
                f.alpha_composite(im.crop((a0, 0, a0 + arm, im.height)), (cx + dx - im.width // 2 + a0, r.FLOOR - im.height))
    f.alpha_composite(table, (cx - table.width // 2, r.FLOOR - table.height))


def main():
    rows = []
    for k in ("a", "b"):
        chair = trim(Image.open(T / f"chair-{k}.png").convert("RGBA"))
        table = trim(Image.open(T / f"table-{k}.png").convert("RGBA"))
        f = bare()
        group(f, 121.2, chair, table, ("aud_gent", None))
        group(f, 125.6, chair, table, ("aud_lady", "aud_popcorn"))
        f.alpha_composite(HER, (r.x(123.4) - 42, r.FLOOR - 84 + 1))
        c = f.crop((r.x(119.0), 40, r.x(128.0), r.FLOOR + 6)).convert("RGB")
        rows.append((k, c.resize((c.width * 3, c.height * 3), Image.NEAREST), chair, table))
    W = rows[0][1].width + 330
    sheet = Image.new("RGB", (W, sum(x[1].height + 24 for x in rows)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for k, img, chair, table in rows:
        d.text((4, y + 4), f"try {k.upper()}: chair {chair.size}, table {table.size}", fill=(0, 0, 0))
        sheet.paste(img, (0, y + 20))
        bx = img.width + 10
        for im in (chair, table):
            big = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
            sheet.paste(big, (bx, y + 20), big)
            bx += big.width + 10
        y += img.height + 24
    sheet.save(r.HERE / "r32-tries.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
