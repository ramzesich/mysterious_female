"""The generator's own flying plane taken out of the throw's frames (it leaves the hand at frame 3; from there the plane
is the game's: his held plane's pixels): in every frame, whatever is not joined to the figure (its largest piece) goes.
UD throw/tm2 -> throw/tm2-clean; UG with his plane throw/tf2-plane -> throw/tf2-clean."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

D = Path(__file__).resolve().parent / "throw"
for src, dst in (("tm2", "tm2-clean"), ("tf2-plane", "tf2-clean")):
    (D / dst).mkdir(exist_ok=True)
    for i in range(13):
        a = np.array(Image.open(D / src / f"{i:02d}.png").convert("RGBA"))
        lab, n = ndimage.label(a[..., 3] > 0, structure=np.ones((3, 3)))
        if n > 1:
            sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
            keep = 1 + int(np.argmax(sizes))
            gone = (lab != keep) & (lab > 0)
            if gone.any():
                print(src, i, "removed", int(gone.sum()), "px")
            a[gone] = 0
        Image.fromarray(a).save(D / dst / f"{i:02d}.png")
