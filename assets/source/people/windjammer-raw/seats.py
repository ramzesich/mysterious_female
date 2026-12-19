"""The guitarist's four listeners (deck 6, the Windjammer; plan 7n's place 4), each as drawn (facing right) on their own seat on green: the first and last frame of their clips. The same four pictures as before
(../wj_*/stand.png), not drawn again: only a stray light pixel taken out of two. 128 x 96, the floor at row 88, their cell's middle column 64. Writes set-<who>.png (the furniture alone), <who>.png;
the sofa's two also with the sofa one flat green (`-flat`: its own pixels came into their sleeves)."""
import sys
import numpy as np
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.append(str(H.parent / "cucina-raw"))
from rough import piece, place, G                                                   # noqa: E402 (La Cucina's)
STILLS = H / "stills"
# who: (px lower than the floor's line, their seat, its middle from theirs, is it over them too)
SEATS = {"burgundy": (1, "club-chair-side", -7, True), "guest": (0, "club-chair-side", -6, True), "beer": (1, "chesterfield-sofa", -11, False), "wine": (1, "chesterfield-sofa", 12, False)}
SPECKS = {"burgundy": (40, 49, (0x33, 0x24, 0x30)), "guest": (25, 40, (0x46, 0x31, 0x40))}   # (a light pixel on his chest; one in her curls)
def still(who): return Image.open(STILLS / f"{who}.png").convert("RGBA")
def build(who, them=True):
    low, seat, off, over = SEATS[who]; c = Image.new("RGB", (128, 96), G); s = piece(seat); place(c, s, 64 + off)
    if them:
        p = still(who); c.paste(p, (24, 8 + low), p)
        if over: place(c, s, 64 + off)
    return c
if __name__ == "__main__":
    STILLS.mkdir(exist_ok=True)
    for w in SEATS:
        p = Image.open(H.parent / f"wj_{w}/stand.png").convert("RGBA") if not (STILLS / f"{w}.png").exists() else still(w)
        if w in SPECKS: x, y, k = SPECKS[w]; p.putpixel((x, y), (*k, 255))
        p.save(STILLS / f"{w}.png"); build(w, False).save(H / f"set-{w}.png"); build(w).save(H / f"{w}.png")
        if not SEATS[w][3]:
            s = np.array(build(w, False)); s[(s != np.array(G)).any(-1)] = (0, 140, 42); c = Image.fromarray(s); c.save(H / f"set-{w}-flat.png")
            p = still(w); c.paste(p, (24, 8 + SEATS[w][0]), p); c.save(H / f"{w}-flat.png")
