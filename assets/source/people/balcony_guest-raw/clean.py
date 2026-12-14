"""The guest locked out on his balcony (10BD): his new clips made ready, into `clips/` (README.md has the jobs). The green pole he was
given to hold taken out of the tug (filled across him where it stood before his robe); the generator's marks out of the stills."""
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
T, OUT = HERE / "tries", HERE / "clips"
PICKS = {"grip": ("grip-1", (0, 1, 2, 5, 6, 7, 8)), "tug": ("tug-loop-3", range(8)), "turn": ("turn-aft-1", range(1, 8)),
         "rap": ("rap-1", range(8)), "inside": ("inside-rap-1", range(8))}

def unpoled(im):
    a = np.array(im).astype(int); h, w = a.shape[:2]
    green = (a[..., 3] > 0) & (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 8)
    for y in range(h):
        xs = np.nonzero(green[y])[0]
        if not len(xs): continue
        l, r = xs.min() - 1, xs.max() + 1
        # (Him on both sides of it: he goes on across; else nothing was there.)
        if a[y, l, 3] and a[y, r, 3]:
            for k, x in enumerate(range(l + 1, r)): a[y, x] = a[y, l if k < (r - l) // 2 else r]
        else:
            a[y, green[y]] = 0
    a[:28, 45:49] = 0                                      # (its last pale px, by his nose)
    return Image.fromarray(a.astype("uint8"))

def aft(im):
    """Mirrored about the door's handle (its column 46.5): he stands aft of it and pulls facing forward (the user, 2026-12-14: "He
    should stand facing left, on the other side of the door handle")."""
    out = Image.new("RGBA", im.size); out.alpha_composite(im.transpose(Image.FLIP_LEFT_RIGHT).crop((im.width - 94, 0, im.width, im.height)))
    return out

for clip, (src, ks) in PICKS.items():
    D = OUT / clip; D.mkdir(parents=True, exist_ok=True)
    for f in D.glob("*.png"): f.unlink()
    for i, k in enumerate(ks):
        im = Image.open(T / src / f"{k}.png").convert("RGBA")
        im = unpoled(im) if clip == "tug" else im
        (aft(im) if clip in ("tug", "grip") else im).save(D / f"{i:02d}.png")
