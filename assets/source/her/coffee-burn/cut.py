"""Her burnt gag (raw/s11, PixMiniMax from start-green.png) made ready: each frame's ground (the generator turned the green
copy of the spot teal) taken out by colour; the coffee, which came orange, turned a coffee brown by its lightness; standing,
the clip's figure is 63 px to her 59 with a skirt to her calves, so rows are cut out of her skirt's plain middle (only
outline and navy across her) until she is 59 px from her head to her feet (the rows above come down; what lies on the
floor stays); her shoes on the floor row (112) in every frame. Frames 0 to 16 (0 the start picture itself, her exact frame in the game) into `clip/`, in
the 128 x 128 `BOX` of make_start.py (the floor on row 112, her middle at `place.json`'s her_x), and laid over the
game's own picture of the spot (`set.png`) for looking at: `preview/`, `preview.gif`, `preview-sheet.png`."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "s11"
HEIGHT, FLOOR = 59, 112
BROWNS = [(0x4b, 0x32, 0x21), (0x6e, 0x4a, 0x2e), (0x9c, 0x6a, 0x43)]     # dark to light


def cut(i):
    f = np.asarray(Image.open(RAW / f"{i}.png").convert("RGB")).astype(int)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    # (Frame 0 is the start picture itself, on its green: her exact frame in the game, so the gag hands over pixel for
    # pixel; the generator's own frames are on its teal.)
    keep = ~((g > r + 60) & (b < 120)) if i == 0 else ~((g > r + 30) & (b > r + 10))
    keep[:20] = False
    out = np.zeros((128, 128, 4), np.uint8)
    out[..., :3] = np.asarray(Image.open(HERE / "start.png").convert("RGB")) if i == 0 else f
    out[..., 3] = keep * 255
    # The coffee: orange (red high, blue low, not her skin's pink) to brown by lightness.
    orange = keep & (r > 150) & (b < 90) & (r - b > 110) & (g < r - 40)
    lum = (r * 299 + g * 587 + b * 114) // 1000
    for y, x in zip(*np.nonzero(orange)):
        out[y, x, :3] = BROWNS[0 if lum[y, x] < 110 else 1 if lum[y, x] < 150 else 2]
    return out


def her_rows(a):
    """Her head's top row and her lowest row (over her own columns, 48 to 74: not the pieces on the floor beyond)."""
    ys = np.nonzero(a[20:FLOOR + 1, 48:74, 3].any(1))[0]
    return 20 + ys.min(), 20 + ys.max()


def shorten(a, n):
    """`n` rows out of her skirt's plain middle: rows whose kept pixels in her columns are one run of navy between two
    dark outline pixels, the lowest such rows taken first; everything above them comes down `n` rows."""
    if n <= 0:
        return a
    plain = []
    for y in range(60, FLOOR - 6):
        xs = np.nonzero(a[y, 40:90, 3])[0]
        if len(xs) < 6 or xs.max() - xs.min() + 1 != len(xs):
            continue
        px = a[y, 40 + xs, :3].astype(int)
        inner = px[1:-1]
        navy = (inner[:, 2] > inner[:, 0] + 15) & (inner.sum(1) < 300)
        if navy.all() and px[0].sum() < 200 and px[-1].sum() < 200:
            plain.append(y)
    take = sorted(plain[-n:]) if len(plain) >= n else None
    assert take, f"not enough plain skirt rows: {plain}"
    rows = [y for y in range(128) if y not in take]
    top = [y for y in rows if y < take[-1]]
    below = [y for y in rows if y > take[-1]]
    b = np.zeros_like(a)
    # (Above the cut comes down n rows; below it stays.)
    stack = np.concatenate([a[top], a[below]])
    b[n:] = stack
    # (What lay on the floor beyond her columns, unshifted, is the same in both: put the bottom back as it was.)
    b[take[-1] + 1:] = a[take[-1] + 1:]
    return b


def main():
    (HERE / "clip").mkdir(exist_ok=True)
    (HERE / "preview").mkdir(exist_ok=True)
    spot = Image.open(HERE / "set.png").convert("RGBA")
    frames = []
    puddle = None
    for i in range(0, 17):
        a = cut(i)
        # (The puddle: the generator dropped it after frame 4 (its 5th), the cup's pieces staying; frame 4's floor rows of
        # coffee carried on under whatever lies there in every frame after.)
        if i == 5:
            rows = a[FLOOR - 2:FLOOR + 1].copy()
            brown = np.array([[tuple(int(v) for v in px[:3]) in set(BROWNS) and px[3] > 0 for px in row] for row in rows], dtype=bool)
            puddle = (rows, brown)
        elif puddle is not None and i > 5:
            rows, brown = puddle
            seg = a[FLOOR - 2:FLOOR + 1]
            put = brown & (seg[..., 3] == 0)
            seg[put] = rows[put]
        top, low = her_rows(a)
        a = shorten(a, (low - top + 1) - HEIGHT)
        top, low = her_rows(a)
        if low != FLOOR:                      # (her shoes on the floor row)
            a = np.roll(a, FLOOR - low, axis=0)
        im = Image.fromarray(a)
        im.save(HERE / "clip" / f"{i}.png")
        p = spot.copy(); p.alpha_composite(im); p.save(HERE / "preview" / f"{i}.png")
        frames.append(p)
        print(i, "rows", her_rows(np.asarray(im)), "height", her_rows(np.asarray(im))[1] - her_rows(np.asarray(im))[0] + 1)
    frames[0].save(HERE / "preview.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    k = 3
    sheet = Image.new("RGB", (9 * (80 * k + 4), 2 * (72 * k + 16)), "white")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(frames):
        x, y = (i % 9) * (80 * k + 4), (i // 9) * (72 * k + 16)
        sheet.paste(f.convert("RGB").crop((30, 46, 110, 118)).resize((80 * k, 72 * k), Image.NEAREST), (x, y))
        d.text((x + 3, y + 72 * k + 2), str(i), fill="black")
    sheet.save(HERE / "preview-sheet.png")


if __name__ == "__main__":
    main()
