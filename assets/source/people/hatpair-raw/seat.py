"""The couple down onto the seats: cut out, they sat 3 px over the chair's slats (the lowest row of the hips 54, the slats' top 57), so three rows come out of the shins and all over
them goes 3 px down; the slivers of the generator's own chairs out. still/her-N.png, him-N.png -> still/her-N-sat.png, him-N-sat.png."""
import numpy as np
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
OUT = (61, 63, 64)   # the shin's plainest rows
for n in "123":
    for who in ("her", "him"):
        a = np.array(Image.open(HERE / f"still/{who}-{n}.png"))
        r, g, b, al = [a[..., i].astype(int) for i in range(4)]
        rows, cols = np.mgrid[0:80, 0:144]
        low = rows > 55
        bad = low & (al > 0) & (((g > r) & (g >= b) & (r + g + b > 150)) | ((r - b > 14) & (r - b < 62) & (r < 160) & (abs(r - g) < 26) & (r + g + b > 190)))
        a[bad, 3] = 0
        a = np.concatenate([np.zeros((3, 144, 4), a.dtype), np.delete(a, OUT, axis=0)])
        # (what hangs alone under the hips, beside the shin: the chair's)
        from scipy import ndimage as nd
        lab, k = nd.label(a[..., 3] > 0, np.ones((3, 3)))
        for i in range(1, k + 1):
            if (lab == i).sum() < 14:
                a[lab == i, 3] = 0
        if who == "him":   # (pinholes in his white shoes)
            for y in range(66, 72):
                xs = np.where(a[y, :, 3])[0]
                for x in range(xs.min(), xs.max()) if len(xs) else ():
                    if not a[y, x, 3]:
                        a[y, x] = (228, 224, 218, 255)
        Image.fromarray(a).save(HERE / f"still/{who}-{n}-sat.png")
