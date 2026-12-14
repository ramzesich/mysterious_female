"""The guest's balcony door, shut (10BD; the user, 2026-12-14: "there's no door, just windows. We should place a balcony door there"):
the two generated from the open door's picture (`unit-ajar-1.png`), made its twin. Everything left of the door leaf is the open
door's own pixels, its handle out (that leaf is the fixed one here); the new leaf's handle and lock 14 px lower, at his chest.
Writes unit-shut-1-clean.png (10BF, the sliding glass) and unit-shut-2-clean.png (10BG, a door with a pane)."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
LOW = 14
far = lambda a, b: max(abs(i - j) for i, j in zip(a, b))
ajar = Image.open(HERE / "unit-ajar-1.png").convert("RGB")
for n, box, edge in ((1, (67, 53, 70, 70), 64), (2, (69, 57, 79, 69), 64)):
    im = Image.open(HERE / f"unit-shut-{n}.png").convert("RGB")
    x0, y0, x1, y1 = box
    base = {x: im.getpixel((x, y0 - 2)) for x in range(x0, x1)}
    piece = {}
    for x in range(x0, x1):
        for y in range(y0, y1):
            c = im.getpixel((x, y))
            bright = min(c) > 0xC0 if n == 1 else far(c, (0xBE, 0xC6, 0xD1)) > 11 and far(c, base[x]) > 16 and c[2] + 30 > c[0]
            if bright:
                piece[x, y] = c
    if n == 1:
        piece[68, 67] = piece[68, 68] = (0x6E, 0x6F, 0x79)
    for x in range(x0, x1):
        for y in range(y0, y1):
            im.putpixel((x, y), im.getpixel((81, y)) if n == 2 and x >= 75 else base[x])
    for (x, y), c in piece.items():
        # (The steel lever a shade darker: grey on the grey rail, it was lost at the game's size.)
        im.putpixel((x, y + LOW), tuple(v * 6 // 10 for v in c) if n == 2 else c)
    im.paste(ajar.crop((0, 0, edge, 112)), (0, 0))
    for x in range(36, 40):                                # (the open leaf's handle)
        for y in range(54, 68):
            im.putpixel((x, y), (0x3A, 0x3C, 0x59))
    for x in range(edge, 115):                             # (one threshold along the whole of it)
        for y in range(105, 112):
            im.putpixel((x, y), ajar.getpixel((x if x >= 112 else 50, y)))
    im.save(HERE / f"unit-shut-{n}-clean.png")

# The chosen one (10BG) standing open, swung into the cabin: the same left half, frame's top and threshold, its handle as low.
im, shut = Image.open(HERE / "unit-open-1.png").convert("RGB"), Image.open(HERE / "unit-shut-2-clean.png").convert("RGB")
grip = {(x, y): im.getpixel((x, y)) for x in range(101, 104) for y in range(62, 75) if max(im.getpixel((x, y))) < 0x90}
for x in range(99, 104):
    for y in range(60, 77):
        im.putpixel((x, y), im.getpixel((x, 58)))
for x in range(102, 113):                                  # (the brown specks along the leaf's top)
    for y in range(11, 20):
        c = im.getpixel((x, y))
        if c[0] > c[2] and c[0] < 0xE0:
            im.putpixel((x, y), im.getpixel((111, 24)))
for (x, y), c in grip.items():
    im.putpixel((x, y + 9), c)
im.paste(shut.crop((0, 0, 64, 112)), (0, 0))
im.paste(shut.crop((64, 105, 128, 112)), (64, 105))
im.paste(shut.crop((115, 0, 128, 112)), (115, 0))
im.save(HERE / "unit-open-1-clean.png")
