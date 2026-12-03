"""Row 84: the thump's tries cut (green, the desk's magenta and the printer's blue, and their near shades, out) and laid
in the game's own desk and printer (the printer under him, the whole desk over him, as the game draws them at the
printer). python preview.py thump-1 thump-2  ->  preview.png (4x, a row a try), preview-<try>.gif (4x)."""
import sys
from pathlib import Path
from PIL import Image
import set as S

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "raw"


def kind(c):
    r, g, b, a = c
    if a < 128: return "x"
    if g > 150 and g > r + 60 and g > b + 60: return "g"
    if r > 150 and b > 150 and g < 130 and abs(r - b) < 90: return "m"
    if b > 160 and b > r + 80 and b > g + 60: return "b"
    return "p"


def cut(img):
    img = img.convert("RGBA"); px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if kind(px[x, y]) != "p":
                px[x, y] = (0, 0, 0, 0)
    return img


def scene(man):
    desk, printer = S.piece("cafe-desk-bare"), S.piece("printer-small")
    img = Image.new("RGBA", (S.W, S.H), (223, 230, 233, 255))
    dy = S.FLOOR + 1 - desk.height
    img.alpha_composite(printer, (S.CHAIR + 26 - printer.width // 2, dy - printer.height))
    img.alpha_composite(man, (0, 0))
    img.alpha_composite(desk, (S.CHAIR + 26 - desk.width // 2, dy))
    return img


if __name__ == "__main__":
    tries = sys.argv[1:]
    Z = 4
    rows = []
    for t in tries:
        fs = [scene(cut(Image.open(RAW / t / f"{i}.png"))) for i in range(13)]
        rows.append(fs)
        big = [f.resize((S.W * Z, S.H * Z), Image.NEAREST) for f in fs]
        big[0].save(HERE / f"preview-{t}.gif", save_all=True, append_images=big[1:] + [big[0]] * 8, duration=70, loop=0)
    sheet = Image.new("RGBA", (13 * (S.W * Z // 2 + 2), len(rows) * (S.H * Z // 2 + 2)), (255, 255, 255, 255))
    for r, fs in enumerate(rows):
        for i, f in enumerate(fs):
            sheet.paste(f.resize((S.W * Z // 2, S.H * Z // 2), Image.NEAREST), (i * (S.W * Z // 2 + 2), r * (S.H * Z // 2 + 2)))
    sheet.save(HERE / "preview.png")
