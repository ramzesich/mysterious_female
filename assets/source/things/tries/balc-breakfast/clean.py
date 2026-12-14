"""The breakfast on deck 10's balcony (178.8 m): the lady of try 1 (10BK) into the couple's old picture, the man, the table, the
breakfast and both chairs as they were. Writes try-1-clean.png, and ../../balc-breakfast.png. (`tools/build_things.py` evens her robe's
pinks: `RECOLOUR`.)"""
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parent
a, b = (np.array(Image.open(D / f"{n}.png").convert("RGBA")) for n in ("two-men", "try-1"))
i, j = a.astype(int), b.astype(int)
pink = (j[..., 0] - j[..., 1] > 22) & (j[..., 2] - j[..., 1] > 8) & (j[..., 2] > 110)      # her robe, its shadows too
hers = (np.abs(i - j).max(2) > 40) | pink & (np.abs(i - j).max(2) > 12)
hers[:, :64] = False
out = a.copy()
out[hers] = b[hers]
for p in (D / "try-1-clean.png", D.parents[1] / "balc-breakfast.png"):
    Image.fromarray(out).save(p)
