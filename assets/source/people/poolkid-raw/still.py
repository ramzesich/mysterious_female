"""His still (tries/still-s11.png) on the one flat ground of rough.py, the green's blends off his outline: set.png."""
from pathlib import Path
import numpy as np
from PIL import Image
from rough import ground
H = Path(__file__).resolve().parent; G = np.array((0, 200, 60))
def still():
    a = np.array(Image.open(H / "tries/still-s11.png").convert("RGB")).astype(int); d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); k = d < 70; k[52:] = False
    t = k & (d > 0); a[t, 1] = np.minimum(a[t, 1], (a[t, 0] * 0.72).astype(int)); o = ground().astype(int); o[k] = a[k]; return o.astype(np.uint8), k
if __name__ == "__main__": Image.fromarray(still()[0]).save(H / "set.png")
