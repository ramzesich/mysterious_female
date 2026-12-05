"""Review of a try (scratch, not part of the build): per frame, her head's middle, her bottom's back edge and its row,
her lowest row; and a strip of her on the real room."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
t = sys.argv[1]
out = sys.argv[2]
files = sorted((HERE / "cut" / t).glob("*.png"))
W = Image.new("RGB", (len(files) * 150, 270))
for k, f in enumerate(files):
    a = np.asarray(Image.open(f).convert("RGBA")).astype(int); m = a[..., 3] > 0
    ys, xs = np.nonzero(m); top = ys.min()
    hx = np.nonzero(m[top:top + 15])[1]
    navy = m & (a[..., 2] > a[..., 0] + 15) & (a[..., :3].sum(2) < 300) & (np.arange(128)[:, None] < 88)
    ny, nx = np.nonzero(navy); bx = nx.max()
    rows = np.nonzero(navy[:, bx - 6:bx + 1].any(1))[0]
    print(k, "head mid %.1f" % hx.mean(), "back", bx, "seat row", rows.max(), "lowest", ys.max(), "px", m.sum())
    r = Image.open(HERE / "set.png").convert("RGBA"); r.alpha_composite(Image.open(f))
    W.paste(r.convert("RGB").crop((58, 20, 108, 110)).resize((150, 270), Image.NEAREST), (k * 150, 0))
W.save(out)
