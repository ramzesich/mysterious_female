"""La Cucina's two diners made again (the user, 2026-12-18): the rough their stills are drawn from. The game's own table and its two chairs on green, 128 x 96, the floor
at row 88, the lady and the man as they were (../cucina_lilac, ../cucina_mustard) at 0.92 of their own size (0.8 in the game until then), each on their chair. Writes set.png
(the furniture alone, on green), rough.png."""
import json, sys
from pathlib import Path
from PIL import Image, ImageOps
H = Path(__file__).resolve().parent; R = H.parents[3]
G = (0, 200, 60); FLOOR, MID = 88, 64
A = json.loads((R / "assets/ship/ship.json").read_text(encoding="utf8")) if (R / "assets/ship/ship.json").exists() else None
def piece(name):
    f = next(v for k, v in (A["frames"].items() if isinstance(A["frames"], dict) else ((q["filename"], q) for q in A["frames"])) if k == name)["frame"]
    im = Image.open(R / "assets/ship" / A["meta"]["image"]).convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])); return im.crop(im.getbbox())
def place(canvas, im, x_mid, foot=FLOOR, flip=False):
    im = ImageOps.mirror(im) if flip else im
    canvas.paste(im, (round(x_mid - im.width / 2), foot - im.height), im)
def person(who, k=0.92):
    im = Image.open(H.parent / who / "stand.png").convert("RGBA"); im = im.crop(im.getbbox())
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
def build(people=True):
    c = Image.new("RGB", (128, 96), G); chair, table = piece("cucina-chair"), piece("cucina-table")
    place(c, chair, MID - 22); place(c, chair, MID + 22, flip=True)
    if people:
        for who, x, flip in (("cucina_lilac", MID - 17, False), ("cucina_mustard", MID + 18, True)):
            im = person(who); a = im.getchannel("A").point(lambda v: 255 if v > 127 else 0); im.putalpha(a); place(c, im, x, flip=flip)
    place(c, table, MID); return c
if __name__ == "__main__":
    build(False).save(H / "set.png"); build().save(H / "rough.png")
