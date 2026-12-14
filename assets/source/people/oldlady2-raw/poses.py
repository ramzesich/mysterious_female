"""The key poses' roughs from stills/read.png: the mojito at the game's size (`glass()`, 8 x 12, the wish's colours), her book closed."""
from pathlib import Path
from PIL import Image, ImageDraw
from rough import bed, LX, W, HT
H = Path(__file__).resolve().parent
C = dict(O="2e222f", w="c7dcd0", W="ffffff", m="239063", M="1ebc73", l="91db69", y="fbff86", d="165a4c")
G = [".....dd.", "....dlyd", "OOOOOdld", "OwMwlOd.", "OmwWwMO.", "OlmwMwO.", "OwMmWmO.", "OMwlmwO.", "OWmMwMO.", "OwWwmwO.", "OwwWwwO.", ".OOOOO.."]
BOOK = ["OOOOOOOOO", "ObbbbbbBO", "ObbbbbbBO", "ObnnnnbBO", "ObnnnnbBO", "ObbbbbbBO", "ObbbbbbBO", "ObbbbbbBO", "ObbbbbbBO", "ObbbbbbBO", "ObbbbbbBO", "OpppppppO", "OOOOOOOOO"]
CB = dict(O="141820", b="456297", B="374e7a", n="c9d3e6", p="edebe5")


def art(rows, c):
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if k != ".": im.putpixel((x, y), tuple(int(c[k][i:i + 2], 16) for i in (0, 2, 4)) + (255,))
    return im


glass = lambda: art(G, C)
book = lambda: art(BOOK, CB)


def on_bed(her):
    im = Image.new("RGBA", (W, HT), (0, 0, 0, 0)); im.alpha_composite(bed, (LX, HT - bed.height)); im.alpha_composite(her); return im


if __name__ == "__main__":
    read = Image.open(H / "stills/read.png")
    bare = read.copy(); p = bare.load()
    for y in range(26, 47):
        for x in range(44, 60):
            r, g, b, a = p[x, y]
            if a and (x > 51 or y < 38) and (b > r or r + g + b < 120 or min(r, g, b) > 200): p[x, y] = (0, 0, 0, 0)
    hand = bare.crop((44, 37, 53, 46))
    a = bare.copy(); a.alpha_composite(book().rotate(90, expand=True).resize((13, 5), 0), (51, 42)); a.alpha_composite(glass(), (46, 29)); a.alpha_composite(hand, (44, 37))
    g = bare.copy(); g.alpha_composite(book(), (50, 27)); g.alpha_composite(hand, (44, 37))
    for n, im in (("hold", a), ("give", g), ("bare", bare)):
        on_bed(im).save(H / f"rough-{n}.png")
    glass().save(H / "mojito.png"); book().save(H / "book-closed.png")
    Z = 8; s = Image.new("RGBA", (3 * 96 * Z, 72 * Z), (120, 170, 205, 255))
    for i, n in enumerate(("hold", "give", "bare")): s.alpha_composite(Image.open(H / f"rough-{n}.png").resize((96 * Z, 72 * Z), 0), (i * 96 * Z, 0))
    s.save(H / "tries/poses.png")
