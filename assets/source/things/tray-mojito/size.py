"""The four tries brought to one glass: `CUT` columns out of the plain middle, the wall's pale bits off, one weave row out of the bamboo; the glass stands
three rows over the bottom one in each (so 34 px up in her hands, where the old lady's clips take it): sized/<n>.png."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
CUT = 6
(H / "sized").mkdir(exist_ok=True)
for n in "1234":
    a = np.array(Image.open(H / "tries" / f"{n}-cut.png").convert("RGBA"))
    r, g, b = (a[..., i].astype(int) for i in range(3))
    wall = (a[..., 3] > 0) & (np.abs(r - 228) + np.abs(g - 217) + np.abs(b - 196) < 60) & (n != "2")
    a[wall] = 0
    if n == "2":
        on = a[..., 3] > 0
        for y in range(1, 4):
            xs = np.where(on[y])[0]
            for x in range(xs.min() + 1, xs.max()):
                if not on[y, x] or (abs(int(a[y, x, 0]) - 228) + abs(int(a[y, x, 1]) - 217) + abs(int(a[y, x, 2]) - 196) < 60): a[y, x] = (199, 207, 214, 255)
    if n == "3": a = np.delete(a, 4, axis=0)
    m = a.shape[1] // 2
    a = np.delete(a, range(m - CUT // 2, m + CUT // 2), axis=1)
    im = Image.fromarray(a); im.save(H / "sized" / f"{n}.png"); print(n, im.size)
