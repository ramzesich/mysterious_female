"""The roulette's two made again (deck 7, the casino's table at 158 m; the user, 2026-12-19, plan 7n's place 5): the rough their stills are drawn from, as the Seven Seas' (../seas-raw/seats.py). The casino's own
table and its two stools on green, 128 x 96, the floor at row 88, the table's middle column 64; the old lady as she was (../roulettelady) at 0.92 of her own size (0.8 in the game until then), off her own
stool and on the room's; the croupier behind the table as she was (../croupier), the table over her. Writes set.png (the furniture alone), rough.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.append(str(H.parent / "cucina-raw"))
from rough import piece, place, G                                                   # noqa: E402 (La Cucina's)
MID, STOOL, HER = 64, 34, -32                                   # (the stools' middles from the table's; her)
def old_lady():
    im = Image.open(H.parent / "roulettelady/stand.png").convert("RGBA"); a = np.array(im).astype(int); Y, X = np.mgrid[:64, :64]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    stool = (Y > 37) & (X < 26) | (Y > 45) & (X < 29) | (Y > 46) & ~((b > r + 8) & (r > 110) & (b > g + 25) | (r > 190) & (r > b + 25)) & ((X < 30) | (Y > 55))
    a[stool] = 0; im = Image.fromarray(a.astype(np.uint8), "RGBA").crop((14, 0, 46, 57)); im = im.resize((round(im.width * .92), round(im.height * .92)), Image.LANCZOS)
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0)); return im
def build(them=True, seat=26):
    c = Image.new("RGB", (128, 96), G); stool, table = piece("casino-stool"), piece("roulette")
    if them:
        im = Image.open(H.parent / "croupier/front.png").convert("RGBA"); place(c, im.crop(im.getbbox()), MID)
    place(c, stool, MID - STOOL); place(c, stool, MID + STOOL, flip=True); place(c, table, MID)
    if them: im = old_lady(); c.paste(im, (MID + HER - im.width // 2 - 1, 88 - seat - round(41 * .92)), im)
    return c
if __name__ == "__main__":
    build(False).save(H / "set.png"); build().save(H / "rough.png")
