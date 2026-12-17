"""The four tries brought to the cake (22 px at its foot): 6 columns out of the plain middle (36 to 30), what is left of the cake on them taken off, a row out of the two thick ones: sized/<n>.png."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; (H / "sized").mkdir(exist_ok=True)
DROP = {"12R": 3, "12U": 4}          # (a row like the one by it)
for n in ("12R", "12S", "12T", "12U"):
    a = np.array(Image.open(H / "tries" / f"{n}-cut.png").convert("RGBA"))
    if n != "12S":
        a[0, 8:28] = 0                                   # (the cake's foot)
        a[1, 9:27] = a[1, 8] if n != "12T" else a[2, 9:27]        # (its outline, the tray's own rim carried through)
    if n in DROP: a = np.delete(a, DROP[n], axis=0)
    a = np.delete(a, range(15, 21), axis=1)
    im = Image.fromarray(a); im.save(H / "sized" / f"{n}.png"); print(n, im.size)
