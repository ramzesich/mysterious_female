"""The joining clips' pictures: her hand empty over the book in her lap (the glass given back), her hand held out once the book is taken, and her getting
up off the lounger (132 x 96, the lounger's 96 px at x 18; she ends on the floor before it, facing forward, barefoot; her book left where she sat)."""
from pathlib import Path
import numpy as np
from PIL import Image
from out import cut_set, barefoot
from sets import stage, S
from still import clean
from poses import book
H = Path(__file__).resolve().parent
BIG, AT = (132, 96), (18, 20)
t9 = np.array(cut_set(Image.open(H / "raw/take-s1/09.png"), "b")); t9[20:42, 60:73] = 0
t9 = clean(Image.fromarray(t9), tone=False)
g = np.array(S("give")).astype(int)
r, gg, b, a = (g[..., i] for i in range(4))
m = np.zeros(a.shape, bool); m[24:39, 58:70] = True
off = m & ((b > r) | (np.minimum(np.minimum(r, gg), b) > 190) | ((r + gg + b < 130) & (np.indices(a.shape)[1] >= 62)))
g[off] = 0
given = clean(Image.fromarray(g.astype("uint8")), tone=False)
for n, im in (("empty", t9), ("given", given)): im.save(H / f"stills/{n}.png")
up = barefoot(Image.open(sorted((H / "raw/walk-hurry-skeleton").glob("*.png"))[3]), 62).transpose(Image.FLIP_LEFT_RIGHT)
bx = up.getbbox(); up = up.crop(bx); up.save(H / "stills/up.png")
lying_book = book().rotate(90, expand=True).resize((13, 5), 0)
if __name__ == "__main__":
    stage("g", (t9, 0, 0)).save(H / "sets/empty.png"); stage("g", (given, 0, 0)).save(H / "sets/given.png")
    stage("g", (S("read"), 0, 0), size=BIG, at=AT).save(H / "sets/up-read.png"); stage("g", (S("doze"), 0, 0), size=BIG, at=AT).save(H / "sets/up-doze.png")
    foot = 96 - 24 + 1
    for n, pics in (("up-end", []), ("up-end-book", [(lying_book, 48, 72 - 32 + 14)])):
        stage("g", *pics, (up, 18, 72 + 1 - up.height), size=BIG, at=AT).save(H / f"sets/{n}.png")
    ns = ["empty", "given", "up-read", "up-doze", "up-end", "up-end-book"]; Z = 4
    s = Image.new("RGB", (3 * (132 * Z + 4), 2 * 96 * Z + 4))
    for i, n in enumerate(ns): q = Image.open(H / f"sets/{n}.png").convert("RGB"); s.paste(q.resize((q.width * Z, q.height * Z), 0), (i % 3 * (132 * Z + 4), i // 3 * (96 * Z + 4)))
    s.save(H / "tries/sets2.png")
