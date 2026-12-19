"""The man in burgundy made again (deck 5, the forward dining room's table at 184.2 m; the user, 2026-12-18, plan 7n): the rough his still is drawn from, as La Cucina's (../cucina-raw/rough.py).
The room's own table and its two velvet armchairs on green, 128 x 96, the floor at row 88, the table's middle column 64; he as he was (../seas_burgundy) at 0.92 of his own size (0.8 in the
game until then), in the right one, its near arm and the table over him. Writes set.png (the furniture alone), rough.png."""
import sys
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.append(str(H.parent / "cucina-raw"))
from rough import piece, person, place, G                                           # noqa: E402 (La Cucina's)
MID, CHAIR, HIM = 64, 19, 14            # (the chairs' middles from the table's; his)
def build(him=True):
    c = Image.new("RGB", (128, 96), G); chair, arm, table = piece("velvet-chair"), piece("velvet-chair-arm"), piece("seas-table-flowers")
    place(c, chair, MID - CHAIR); place(c, chair, MID + CHAIR, flip=True)
    if him:
        im = person("seas_burgundy"); im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 127 else 0)); place(c, im, MID + HIM, flip=True); place(c, arm, MID + 19, flip=True)
    place(c, table, MID); return c
def still():
    """The approved still on the exact furniture and flat green: the clips' first frame (man.png)."""
    from cut import man
    c, m = Image.open(H / "set.png").convert("RGB"), man(H / "tries/man-s3.png"); c.paste(m, (24, 8), m)
    place(c, piece("velvet-chair-arm"), MID + CHAIR, flip=True); place(c, piece("seas-table-flowers"), MID); return c
if __name__ == "__main__":
    build(False).save(H / "set.png"); build().save(H / "rough.png")
    if (H / "tries/man-s3.png").exists(): still().save(H / "man.png")
