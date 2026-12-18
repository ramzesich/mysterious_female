"""The start pictures on grounds the generator keeps: starts/k-<name>.png (green, where the drink is only in the blender, which the game has itself) and starts/b-<name>.png (blue, the drink in the air or on someone)."""
from PIL import Image
import numpy as np
from starts import H, O, flat
GREEN, BLUE = (0, 200, 60), (50, 110, 235)
def ground(o, c):
    o = o.copy(); m = o.astype(int); o[(np.minimum(m[..., 0], m[..., 2]) - m[..., 1]) > 60] = c; return Image.fromarray(o)
load = lambda n: np.array(Image.open(O / f"{n}.png").convert("RGB"))
if __name__ == "__main__":
    S = {n: load(n) for n in ("base", "press", "green")}; S["burst"] = flat(H / "tries/burst-2.png"); S["hold"] = flat(H / "tries/hold-1.png"); S["squeeze"] = flat(H / "tries/squeeze-1.png")
    for n in ("base", "press", "hold", "squeeze"): ground(S[n], GREEN).save(O / f"k-{n}.png")
    for n in ("press", "burst", "green", "base"): ground(S[n], BLUE).save(O / f"b-{n}.png")
    for n in ("her-stand", "her-run1", "her-run3", "her-run5", "her-run7", "her-green"): ground(load(n), BLUE).save(O / f"b-{n}.png")
