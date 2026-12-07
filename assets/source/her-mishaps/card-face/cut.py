"""Her groping clip (try `b` or `a`) with the magenta panel taken out: each frame into done-<try>/<i>.png, the panel's middle in
each in done-<try>/card.json. The panel's px not under the game's card (9 x 11 with its outline) take the colour of the
nearest px of hers."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
for name, n in (("a", 16), ("b", 20)):
    out = HERE / f"done-{name}"
    out.mkdir(exist_ok=True)
    at = []
    for i in range(n + 1):
        a = np.array(Image.open(HERE / f"{name}/{i}.png").convert("RGBA")).astype(int)
        r, g, b, al = (a[..., k] for k in range(4))
        m = (al > 0) & (r > g + 70) & (b > g + 70)
        core = (al > 0) & (r > 220) & (b > 220) & (g < 60)
        ys, xs = np.nonzero(core)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        cx, cy = round((x0 + x1) / 2), round((y0 + y1) / 2)
        left = [(y, x) for y, x in zip(*np.nonzero(m)) if abs(x - cx) > 4 or abs(y - cy) > 5]
        good = np.argwhere((al > 0) & ~m)
        for y, x in zip(*np.nonzero(m)):
            q = good[np.argmin(((good - (y, x)) ** 2).sum(1))]
            a[y, x] = a[q[0], q[1]]
        Image.fromarray(a.astype("uint8")).save(out / f"{i}.png")
        at.append([int(cx), int(cy)])
        print(name, i, (x1 - x0 + 1, y1 - y0 + 1), (cx, cy), "left", len(left), "feet", np.nonzero(al.any(1))[0].max())
    (out / "card.json").write_text(json.dumps(at), encoding="utf8")
