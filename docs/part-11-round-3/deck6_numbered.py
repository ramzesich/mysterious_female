"""Deck 6's preview with every item numbered for the user (2026-12-02: "Enumerate them for me, and I will get back to you
with the issues"): the two strips of deck6_preview.py with a numbered tag over each item's metre (clips too, where they
play). Into docs/part-11-round-3/deck6/numbered-inside.png, numbered-promenade.png.
    python docs/part-11-round-3/deck6_numbered.py"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck6_preview as V  # noqa: E402

# (After the user's points of 2026-12-02: the basket, the stool's stretch, the pile and the assistant's bookcase moved; the
# cup in the cymbal's place; the flight case (12) waiting for the user's word; the binoculars on the window bay's sill.)
INSIDE = [(1, 128.30, "28"), (2, 171.0, "22"), (3, 175.64, "29"), (4, 177.9, "59"), (5, 164.2, "60"), (6, 154.6, "33"),
          (8, 135.46, "1"), (9, 148.29, "2"), (10, 216.1, "N3"), (11, 222.75, "cup"), (12, 233.2, "popcorn"), (18, 125.2, "L3")]
PROM = [(13, 101.2, "binoc."), (14, 151.5, "75"), (15, 170.8, "76"), (16, 199.0, "77")]


def tags(img, m0, items):
    d = ImageDraw.Draw(img)
    for n, m, _ in items:
        x, y = int(V.px(m, m0)), V.FLOOR - 104
        d.rectangle((x - 9, y - 7, x + 9, y + 7), fill=(255, 230, 0), outline=(0, 0, 0))
        d.text((x - (6 if n > 9 else 3), y - 6), str(n), fill=(0, 0, 0))
        d.line((x, y + 7, x, y + 14), fill=(255, 230, 0))


def main():
    inside, prom = V.strip("deck6-inside-strip.png"), V.strip("prom6-strip.png")
    V.statics_inside(inside)
    V.statics_prom(prom)
    tags(inside, 117, INSIDE)
    tags(prom, 98, PROM)
    for img, m0, crop, name, label in ((inside, 117, (118, 237), "numbered-inside.png", "deck 6 inside, numbered"),
                                       (prom, 98, (98, 215), "numbered-promenade.png", "deck 6's promenade, numbered")):
        a, b = [int(V.px(v, m0)) for v in crop]
        rows = V.walk.rows_of(img.convert("RGB").crop((a, 0, b, img.height)), crop[0], label=label)
        rows.resize((rows.width * 2, rows.height * 2), Image.NEAREST).save(V.OUT / name)
        print(V.OUT / name)


if __name__ == "__main__":
    main()
