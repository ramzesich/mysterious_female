"""The cleaned clips tiled for a look: tries/c-him.png, tries/c-wet.png."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; C = H / "clean"
def sheet(names, box, n, out, S, both=False):
    w, h = (box[2] - box[0]) * S, (box[3] - box[1]) * S; rows = []
    for nm in names: L = sorted((C / nm).glob("*.png")); rows += [(nm, L[i:i + n]) for i in range(0, len(L), n)]
    o = Image.new("RGB", (w * n, h * len(rows)), (120, 100, 90)); d = ImageDraw.Draw(o)
    for j, (nm, L) in enumerate(rows):
        for i, f in enumerate(L):
            m = Image.open(f)
            if both: m.alpha_composite(Image.open(C / nm.replace("him-", "juice-") / f.name))
            m = m.crop(box).resize((w, h), 0); o.paste(m, (i * w, j * h), m); d.text((i * w + 3, j * h + 2), f"{nm} {f.stem}", fill="white")
    o.save(H / f"tries/{out}.png"); print(o.size)
sheet(["him-fumble", "him-hold", "him-squeeze", "him-nod"], (24, 40, 86, 84), 9, "c-him", 4); sheet(["him-wet"], (4, 0, 124, 128), 7, "c-wet", 3, True)
