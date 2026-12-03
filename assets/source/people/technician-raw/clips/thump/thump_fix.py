"""Row 84, the thump mended by rule (2026-12-03), try 2 (`raw/thump-2`, PixMiniMax 9f64db07-...):
  - cut: green, the desk's magenta and the printer's blue out (`preview.cut`), then the specks (`../cut.py`), and the
    generator's leftovers along the desk's top (anything right of his knees, x 46 on, in rows 30 to 40) and its printer
    greys left round his wrist (x 40 on, above row 30);
  - from row 40 down (the seat, his legs, the chair's base) every frame is frame 0's: nothing there moves;
  - his head and his fist are the generator's (a paste of frame 0's head gave two heads; the fist meets the printer's
    top outline, row 18, at the thump);
  - the last frame is frame 0 exactly (the pinned pose).
    python thump/thump_fix.py   (from clips/)  ->  clips/thump/frames/<i>.png (64 x 64, the chair's middle at x 26)
"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import cut as C  # noqa: E402
import preview as P  # noqa: E402

RAW = HERE.parent / "raw" / "thump-2"
OUT = HERE / "frames"
N = 13
HEAD = (22, 12, 37, 22)          # (x0, y0, x1, y1): frame 0's hair and face, above the collar
GREYS = {(0x7f, 0x70, 0x8a), (0x62, 0x55, 0x65), (0x9b, 0xab, 0xb2)}


def cleaned(i):
    im = C.cut(P.cut(Image.open(RAW / f"{i}.png")))
    px = im.load()
    for y in range(64):
        for x in range(im.width):
            if not px[x, y][3]:
                continue
            if x >= 46 and 30 <= y <= 40:
                px[x, y] = (0, 0, 0, 0)
            elif x >= 40 and y < 30 and px[x, y][:3] in GREYS:
                px[x, y] = (0, 0, 0, 0)
    return im


def head_of(f0):
    p = f0.load()
    return {(x, y): p[x, y] for y in range(HEAD[1], HEAD[3]) for x in range(HEAD[0], HEAD[2]) if p[x, y][3]}


def best(img, head):
    p = img.load()
    score = lambda dx, dy: sum(1 for (x, y) in head if 0 <= x + dx < img.width and 0 <= y + dy < 64 and p[x + dx, y + dy][3]) \
        - sum(1 for y in range(HEAD[1], HEAD[3]) for x in range(HEAD[0], HEAD[2]) if (x - dx, y - dy) not in head
              and 0 <= x < img.width and p[x, y][3] and (x, y + 0) and x < HEAD[2] - 1)
    return max(((dx, dy) for dx in range(-5, 6) for dy in range(-4, 5)), key=lambda d: (score(*d), -abs(d[0]) - abs(d[1])))


def main():
    OUT.mkdir(exist_ok=True)
    f0 = cleaned(0)
    head = head_of(f0)
    rows = {}
    for (x, y) in head:
        rows.setdefault(y, []).append(x)
    p0 = f0.load()
    for i in range(N):
        im = f0.copy() if i in (0, N - 1) else cleaned(i)
        px = im.load()
        if 0 < i < N - 1:
            # The seat, the legs, the base: frame 0's.
            for y in range(40, 64):
                for x in range(im.width):
                    px[x, y] = p0[x, y]
            print(i)
        im.save(OUT / f"{i}.png")


if __name__ == "__main__":
    main()
