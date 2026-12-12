"""The cup (cup2.png, its look chosen for reading as a paper cup on its side) brought to the game's size by leaving out
plain rows and columns, its rim's ring kept whole (no resampling): cup/cup.png.

    python assets/source/people/golfer-raw/cup/cut.py"""
from pathlib import Path
from PIL import Image
import numpy as np
R = Path(__file__).resolve().parent
a = np.array(Image.open(R / "cup2.png").convert("RGBA"))[5:21, 2:21]   # its drawn box, 19 x 16
rows = [r for r in range(16) if not 4 <= r <= 10]                       # the straight middle of the mouth and body
cols = [c for c in range(19) if not 8 <= c <= 14]                       # the plain body, its rim band and its end kept
out = a[np.ix_(rows, cols)]
Image.fromarray(out).save(R / "cup.png")
print(out.shape)
