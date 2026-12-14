"""Where her book's blue is in each clean frame of the old lady's (assets/source/people/oldlady2-raw/clean): per frame its pieces (box, count) and its colours."""
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
from scipy import ndimage
H = Path(__file__).resolve().parents[3] / "assets/source/people/oldlady2-raw/clean"
for c in ("read", "look", "take", "sip", "sip2", "back", "give", "nod", "doze", "upread", "updoze", "hurry"):
    for p in sorted((H / c).glob("*.png")):
        a = np.array(Image.open(p).convert("RGBA")).astype(int); r, g, b, al = (a[..., i] for i in range(4))
        m = (al > 0) & (b > r + 14) & (b > g + 8)
        lab, n = ndimage.label(m, np.ones((3, 3)))
        out = []
        for i in range(1, n + 1):
            y, x = np.where(lab == i); out.append((x.min(), y.min(), x.max(), y.max(), len(x)))
        cols = Counter("%02x%02x%02x" % tuple(v) for v in a[m][:, :3])
        if out: print(c, p.stem, [tuple(map(int, o)) for o in out], dict(cols))
