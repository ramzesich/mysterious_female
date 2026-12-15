"""11DR's bottle drawn over by rule (the try's was a blob): upright in his fist, a white nozzle, a pale label; its blues are what the game turns into each colour.
still/start.png (on green, his clips' first frame), still/start-cut.png"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ART = ("..WW...", "..Ww...", ".WWww..", "OBBBDO.", "OLBBDO.", "OLBBDO.", "OPPPPO.", "OPPPPO.", "OLBBDO.", "OLBBDO.", "OBBBDO.", ".OOOO..")
C = {"W": (244, 247, 246), "w": (190, 196, 204), "O": (14, 66, 128), "B": (31, 171, 231), "D": (20, 120, 190), "L": (126, 214, 250), "P": (214, 240, 252)}


def put(im, x0, y0, art=ART):
    """The bottle at (x0, y0), whatever of his hand was there before it over it."""
    old = im.copy()
    for y, r in enumerate(art):
        for x, c in enumerate(r):
            if c != ".":
                im.putpixel((x0 + x, y0 + y), C[c] + (255,))
    for y in range(y0 + 6, y0 + 12):
        for x in range(x0 - 1, x0 + 8):
            q = old.getpixel((x, y))
            if q[3] and q[0] - q[2] > 35 and (x <= x0 + 1 or x >= x0 + 4):
                im.putpixel((x, y), q)
    return im


if __name__ == "__main__":
    im = Image.open(HERE / "still/cut-2.png").convert("RGBA")
    for x in range(70, 81):                                         # (the blob out)
        for y in range(34, 47):
            r, g, b, a = im.getpixel((x, y))
            if a and (b - r > 60 or (min(r, g, b) > 130 and x < 76) or (g - r > 60)):
                im.putpixel((x, y), (0, 0, 0, 0))
    put(im, 73, 34); im.save(HERE / "still/start-cut.png")
    g = Image.new("RGBA", im.size, (0, 177, 64, 255)); g.alpha_composite(im); g.convert("RGB").save(HERE / "still/start.png")
    g.crop((24, 24, 104, 92)).resize((1120, 952), 0).convert("RGB").save(HERE / "now.png")
