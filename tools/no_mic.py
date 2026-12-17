"""The wedding planner's headset microphone taken off (the user, 2026-12-17: "Remove that mic from her mouth"): a few dark px before her mouth that read as a cigarette. In profile, facing
right: in the rows of her lower face, whatever stands further out than the face's own outline goes. `python tools/no_mic.py` does her source frames (once; a second run changes nothing);
`tools/build_wedding.py` asks `off()` for its frames."""
from pathlib import Path
import numpy as np
from PIL import Image

SRC = Path(__file__).resolve().parents[1] / "assets/source/people/planner"


def off(a):
    """`a`: RGBA, changed in place; how many px went."""
    on = a[..., 3] > 0; top = int(np.nonzero(on.any(1))[0].min()); n = 0
    r, g, b = (a[..., i].astype(int) for i in range(3)); skin = on & (r > 190) & (g > 110) & (b > 70) & (r - b > 50)
    brow = int(np.nonzero(on[top:top + 8].any(0))[0].max())      # (how far her hair comes over her brow: her face ends about there, her raised hands further out)
    for y in range(top + 9, top + 15):
        xs = np.nonzero(skin[y])[0]; xs = xs[xs <= brow + 1]
        if not len(xs): continue
        # (The face is one run of skin from its right end; its outline one px beyond.)
        e = xs.max()
        for x in range(e + 2, min(a.shape[1], e + 10)):
            if skin[y, x]: break
            if on[y, x] and a[y, x, :3].max() < 90: a[y, x] = 0; n += 1
    return n


def main():
    for p in sorted(SRC.rglob("*.png")):
        if p.stem in ("front", "back"): continue
        a = np.array(Image.open(p).convert("RGBA")); n = off(a); print(p.relative_to(SRC), n)
        if n: Image.fromarray(a).save(p)


if __name__ == "__main__":
    main()
