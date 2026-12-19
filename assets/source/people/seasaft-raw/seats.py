"""The man in white made again (deck 5, the Seven Seas' table at 221.8 m; the user, plan 7n): the rough his still is drawn from, as the forward room's (../seas-raw/seats.py). The room's own table and its
two chairs on green, 128 x 96, the floor at row 88, the table's middle column 64; he as he was (../seas_white) at 0.92 of his own size, on the right one, the table over him.
Writes set.png (the furniture alone), rough.png, and, from his approved still, man.png (the clips' first frame)."""
import sys
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.append(str(H.parent / "cucina-raw"))
from rough import piece, person, place, G                                           # noqa: E402 (La Cucina's)
MID, CHAIR, HIM, STILL = 64, 23, 14, "tries/man-s3.png"         # (the chairs' middles from the table's; his)
def build(him=True):
    c = Image.new("RGB", (128, 96), G); chair, table = piece("dining-chair-side"), piece("seas-table-dinner")
    place(c, chair, MID - CHAIR); place(c, chair, MID + CHAIR, flip=True)
    if him: im = person("seas_white"); im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0)); place(c, im, MID + HIM, flip=True)
    if him: c.paste(G, (MID, 40, MID + 14, 66))                 # (his hands stopped short of the wine glass: they ran into it)
    place(c, table, MID); return c
def still():
    from cut import man
    c, m = Image.open(H / "set.png").convert("RGB"), man(H / STILL); c.paste(m, (24, 8), m); place(c, piece("seas-table-dinner"), MID); return c
if __name__ == "__main__":
    build(False).save(H / "set.png"); build().save(H / "rough.png")
    if (H / STILL).exists(): still().save(H / "man.png")
