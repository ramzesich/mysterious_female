"""46's board as a piece: from redraw-1.png, what differs from the place (../pipe/canvas.png) down to the board's foot
(row 114 of the canvas, its door's lower edge on row 115); the conduit to the floor left out (the user, 2026-11-30:
"Remove the grey pole below the board. The board is mounted onto the wall"); holes the outline encloses filled from the
redraw. Into piece.png (its box's top left at canvas x 119, row 56 + top), and its 20% wash toward the wall,
piece-w20.png (the user: "Him and the board are a little bit washed"), and in-place-x4.png."""
from pathlib import Path
from PIL import Image
H = Path(__file__).parent
base = Image.open(H.parent / "pipe" / "canvas.png").convert("RGB")
rd = Image.open(H / "redraw-1.png").convert("RGB")
X0, Y0 = 90, 56
keep = set()
for y in range(96):
    for x in range(96):
        cy = y + Y0
        if cy > 115 or (cy == 115 and x <= 45):
            continue
        if sum(abs(p - q) for p, q in zip(rd.getpixel((x, y)), base.getpixel((x + X0, cy)))) > 45:
            keep.add((x, y))
xs = [p[0] for p in keep]; ys = [p[1] for p in keep]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
# outside = reached from the box's edge through pixels not kept
out, stack = set(), [(x, y) for x in range(x0 - 1, x1 + 2) for y in (y0 - 1, y1 + 1)] + [(x, y) for y in range(y0 - 1, y1 + 2) for x in (x0 - 1, x1 + 1)]
while stack:
    p = stack.pop()
    if p in out or p in keep or not (x0 - 1 <= p[0] <= x1 + 1 and y0 - 1 <= p[1] <= y1 + 1):
        continue
    out.add(p)
    stack += [(p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)]
piece = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1))
for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
        if (x, y) not in out:
            piece.putpixel((x - x0, y - y0), rd.getpixel((x, y)) + (255,))
piece.save(H / "piece.png")
WALL = (233, 223, 204)
w = piece.copy()
for y in range(w.height):
    for x in range(w.width):
        r, g, b, a = w.getpixel((x, y))
        if a:
            w.putpixel((x, y), tuple(round(c * 0.8 + k * 0.2) for c, k in zip((r, g, b), WALL)) + (255,))
w.save(H / "piece-w20.png")
print("piece", piece.size, "at canvas", x0 + X0, y0 + Y0)
im = base.convert("RGBA")
im.alpha_composite(w, (x0 + X0, y0 + Y0))
im.crop((60, 40, 208, 160)).resize((148 * 4, 120 * 4), Image.NEAREST).save(H / "in-place-x4.png")
