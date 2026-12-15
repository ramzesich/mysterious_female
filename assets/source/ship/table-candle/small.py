"""The tries (16 to 20 px, half a metre at the ship's scale) brought to a table candle's size by leaving out whole rows and columns of their plain parts."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
KEEP = {  # try: (rows, columns) kept, of the picture trimmed
    "1": ([0, 1, 3, 4, 5, 6, 8, 9, 11, 14, 16, 17], [0, 1, 2, 4, 5, 6, 7, 8, 9]),
    "2": ([1, 2, 3, 5, 6, 7, 9, 11, 13, 14], [0, 1, 4, 5, 6, 7, 8, 9, 12, 13]),
    "3": ([1, 2, 4, 5, 7, 8, 10, 11, 12, 14, 16, 18, 19], [1, 3, 4, 5, 6, 7, 8, 10]),
    "4": ([0, 1, 2, 3, 5, 6, 7, 12, 14, 15, 18], [0, 2, 3, 4, 5, 6, 7, 8, 9, 11]),
}
(HERE / "small").mkdir(exist_ok=True)
for n, (rows, cols) in KEEP.items():
    im = Image.open(HERE / f"tries/{n}.png").convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 * (v > 127)))
    im = im.crop(im.getbbox())
    out = Image.new("RGBA", (len(cols), len(rows)))
    for y, r in enumerate(rows):
        for x, c in enumerate(cols):
            out.putpixel((x, y), im.getpixel((c, r)))
    out.save(HERE / f"small/{n}.png")
