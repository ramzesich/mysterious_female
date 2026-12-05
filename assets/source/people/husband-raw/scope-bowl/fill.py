"""The bowl filling, by rule: what c1 (overfilled) has that b7 (the empty bowl) has not is the heap; it rises from the
bowl's foot row by row. Both are cut and their bowls darkened first (`bowl.mend`, the drips out), so the filling ends
exactly on the eat clip's first frame. To clip/fill-bowl/NN.png (STEPS frames, the last the eat clip's first)."""
from pathlib import Path
import numpy as np
from PIL import Image
from cut import cut
from bowl import mend

HERE = Path(__file__).parent
STEPS = 10

if __name__ == "__main__":
    b = mend(np.asarray(cut(HERE / "tries" / "b7.png")), 104)
    c = np.asarray(Image.open(HERE / "clip" / "eat-bowl" / "00.png").convert("RGBA"))
    new = np.any(b != c, axis=2)
    ys = np.nonzero(new & (c[..., 3] > 0))[0]
    rim, top = ys.max(), ys.min()
    out = HERE / "clip" / "fill-bowl"
    out.mkdir(parents=True, exist_ok=True)
    row = np.arange(c.shape[0])[:, None]
    for i in range(STEPS):
        cutoff = rim - (i / (STEPS - 1)) * (rim - top)
        f = b.copy()
        show = new & (row >= cutoff)
        f[show] = c[show]
        Image.fromarray(c if i == STEPS - 1 else f).save(out / f"{i:02d}.png")
