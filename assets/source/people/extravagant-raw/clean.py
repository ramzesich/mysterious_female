"""The three ladies (tries/turban, hat, beehive.png) on one flat green, its tints in their glasses and hair gone: <name>.png, and the same
rule for their clips' frames (`cleaned`)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; GREEN = (0, 200, 60)


def ground(a):
    r, g, b = (a[..., i].astype(int) for i in range(3))
    return g - np.maximum(r, b) > 70


def cleaned(im):
    a = np.array(im.convert("RGB")); k = ground(a); r, g, b = (a[..., i].astype(int) for i in range(3))
    t = ~k & (g > np.maximum(r, b) + 12); a[t, 1] = np.maximum(r, b)[t]; a[k] = GREEN
    return Image.fromarray(a)


if __name__ == "__main__":
    for n in ("turban", "hat", "beehive"): cleaned(Image.open(H / f"tries/{n}.png")).save(H / f"{n}.png")
    s = 9; o = Image.new("RGB", (3 * 60 * s, 76 * s))
    for i, n in enumerate(("turban", "hat", "beehive")): o.paste(Image.open(H / f"{n}.png").crop((2, 10, 62, 86)).resize((60 * s, 76 * s), 0), (i * 60 * s, 0))
    o.save(sys.argv[1])
