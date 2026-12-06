"""The duty-free carton made wider and higher (the user, 2026-12-06, after playing it: "Widen this crate even more. Also,
it can be a bit higher too"): try E (`try-e.png`, 32 x 19 drawn) with plain parts of its own repeated, nothing
resampled: its column 7 (the box's plain face left of the tape, the dolly's plain run under it) and column 23 (the same
right of the tape) each six more times; its row 5 (the box's plain face, the tape's plain part) four more times. The
wheels, the tape's corner and the outline are kept as drawn. 44 x 23 into assets/source/things/duty-carton.png.

    python assets/source/things/tries/duty-carton/widen.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
COLS = {7: 6, 23: 6}
ROWS = {5: 4}


def main():
    im = Image.open(HERE / "try-e.png").convert("RGBA")
    im = im.crop(im.getbbox())
    xs = [x for x in range(im.width) for _ in range(1 + COLS.get(x, 0))]
    ys = [y for y in range(im.height) for _ in range(1 + ROWS.get(y, 0))]
    src, out = im.load(), Image.new("RGBA", (len(xs), len(ys)), (0, 0, 0, 0))
    px = out.load()
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            px[i, j] = src[x, y]
    out.save(HERE.parent.parent / "duty-carton.png")
    print(out.size)


if __name__ == "__main__":
    main()
