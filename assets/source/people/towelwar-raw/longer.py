"""The towel made longer (the user, 2026-12-13: "11B, but the towel should be longer"): its own plain middle columns said over,
where the two ends of what is said over meet best; the gathered ends, the fists and both ladies as they are, only further
apart. From still-11C.png (purple). `longer(im, n)`; run alone: still-11F (+16 px), still-11G (+28).

    python assets/source/people/towelwar-raw/longer.py"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent


def longer(im, n):
    diff = lambda a, b: sum(sum(abs(p - q) for p, q in zip(im.getpixel((a, y)), im.getpixel((b, y)))) for y in range(30, 50))
    # (a piece w wide from column a, said over m times: w * m = n, its last column meeting its first)
    best = min(((diff(a + w - 1, a - 1) + diff(a, a + w), a, w) for w in range(7, 17) if n % w == 0 for a in range(52, 77 - w)), default=None)
    _, a, w = best
    out = Image.new("RGBA", (im.width + n, im.height), (0, 0, 0, 0))
    out.paste(im.crop((0, 0, a + w, im.height)), (0, 0))
    for k in range(n // w):
        out.paste(im.crop((a, 0, a + w, im.height)), (a + w * (k + 1), 0))
    out.paste(im.crop((a + w, 0, im.width, im.height)), (a + w + n, 0))
    # (Below the towel nothing but air stands in those columns; the feet are outside them.)
    print(n, "from column", a, "a piece of", w, "seam", best[0])
    return out


if __name__ == "__main__":
    src = Image.open(HERE / "still-11C.png").convert("RGBA")
    for name, n in (("11F", 16), ("11G", 28)):
        longer(src, n).save(HERE / f"still-{name}.png")
