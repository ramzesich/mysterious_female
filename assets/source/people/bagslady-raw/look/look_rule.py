"""Her look into the bags (the user, 2026-12-09: KH, "her sunglasses face"): four generated tries of the look lifted
her head and turned her face to us with clear reading glasses and an older face, unlike her stand. So the look is
the approved end pose itself (`end-2-clean.png`) with its bowed head nodding over the bags by rule: the head's pixels
(x 42 on, rows to 30; the back of the hair at x 40-41 to row 24, at x 39 to row 21) moved 1 px down and back,
up and down only (moved forward too, a gap opened at the back of her neck), frame by frame, the rest still.
Writes `clip/look-<n>.png`."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
END = Image.open(HERE / "end-2-clean.png").convert("RGBA")
NOD = [(0, 0), (0, 0), (0, 1), (0, 1)]


def head(x, y):
    return (x >= 42 and y <= 30) or (40 <= x <= 41 and y <= 24) or (x == 39 and y <= 21)


def frame(dx, dy):
    body = END.copy()
    hd = Image.new("RGBA", END.size)
    for y in range(END.height):
        for x in range(END.width):
            if head(x, y) and END.getpixel((x, y))[3]:
                hd.putpixel((x, y), END.getpixel((x, y)))
                body.putpixel((x, y), (0, 0, 0, 0))
    out = body.copy()
    out.alpha_composite(hd, (dx, dy))
    return out


if __name__ == "__main__":
    (HERE / "clip").mkdir(exist_ok=True)
    for n, (dx, dy) in enumerate(NOD):
        frame(dx, dy).save(HERE / "clip" / f"look-{n}.png")
    print(len(NOD), "frames")
