"""Magnum's sitters' sip loops (row 32 made over, 2026-12-06): PixMiniMax from each chosen picture (try A) pinned back
to it, 8 frames (raw-1 to raw-8; raw-0 is the input). The generator shifted the chair's colours a little: every px
outside the sitter's own area (the inpaint's mask, x 18 to 45, y 4 on) is set back to the picture's own, so the chair
is the approved chair's in every frame. Into <name>/<i>.png (0 the picture, 1 to 7 the frames; raw-8 is the pin, the
picture again). And a strip per sitter at 6x, sip-strips.png.

    python assets/source/people/magnums-raw/sip/cut.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
TRIES = HERE.parent / "tries"
NAMES = ("gentleman", "wife", "husband")


def inside(x, y):
    return 18 <= x < 46 and y >= 4


def main():
    rows = []
    for n in NAMES:
        src = Image.open(TRIES / f"{n}-a.png").convert("RGBA")
        frames = [src]
        for i in range(1, 8):
            f = Image.open(HERE / n / f"raw-{i}.png").convert("RGBA")
            px, sp = f.load(), src.load()
            for y in range(64):
                for x in range(64):
                    if not inside(x, y):
                        px[x, y] = sp[x, y]
            frames.append(f)
        for i, f in enumerate(frames):
            f.save(HERE / n / f"{i}.png")
        moved = []
        for f in frames[1:]:
            a, b = f.convert("RGB"), src.convert("RGB")
            box = [(x, y) for y in range(64) for x in range(64) if a.getpixel((x, y)) != b.getpixel((x, y)) or f.getpixel((x, y))[3] != src.getpixel((x, y))[3]]
            moved.append((min(p[0] for p in box), min(p[1] for p in box), max(p[0] for p in box), max(p[1] for p in box), len(box)) if box else None)
        print(n, moved)
        strip = Image.new("RGB", (8 * 64 * 6, 64 * 6), (88, 56, 40))
        for i, f in enumerate(frames):
            big = f.resize((384, 384), Image.NEAREST)
            strip.paste(big, (i * 384, 0), big)
        rows.append(strip)
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
    for k, r in enumerate(rows):
        sheet.paste(r, (0, k * r.height))
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.NEAREST).save(HERE / "sip-strips.png")


if __name__ == "__main__":
    main()
