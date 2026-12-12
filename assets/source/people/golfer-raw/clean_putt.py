"""putt4 with the generator's stray blob taken out (frame 6: a dark 15 px speck ahead of him, read as a puck): every
frame's largest connected part kept, into raw/putt4-clean/.

    python assets/source/people/golfer-raw/clean_putt.py"""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage
R = Path(__file__).resolve().parent / "raw"
S, O = R / "putt4", R / "putt4-clean"
O.mkdir(exist_ok=True)
for f in sorted(S.glob("*.png")):
    a = np.array(Image.open(f).convert("RGBA"))
    lab, n = ndimage.label(a[:, :, 3] > 0, structure=np.ones((3, 3)))
    if n > 1:
        keep = 1 + int(np.argmax(ndimage.sum(a[:, :, 3] > 0, lab, range(1, n + 1))))
        a[lab != keep] = 0
        print(f.name, "kept 1 of", n)
    Image.fromarray(a).save(O / f.name)
