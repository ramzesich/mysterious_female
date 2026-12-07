"""Each look's two redrawn parts made one room (2026-12-07): part 2 brought to part 1's colours row by row over the bare wall
between the chart and the scale (x 176 to 182), cut at 179; the tube over the desk a copy of the counter's; the door by its own pixels and the floor the rough's. Writes
<look>.png, and looks.png (3x: her and the pieces laid in roughly)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import flat  # noqa: E402

sys.path.insert(0, str(flat.ROOT / "tools"))
import redecorate_rooms as RR  # noqa: E402

OVER, CUT = 176, 179


def room(k):
    a = np.array(Image.open(H / f"{k}-p1.png").convert("RGB")).astype(float)
    b = np.array(Image.open(H / f"{k}-p2.png").convert("RGB")).astype(float)
    wa, wb = np.median(a[:, OVER:OVER + 7], 1), np.median(b[:, 0:7], 1)
    # (Only the wall's own pixels are moved, by how near each is to its row's wall colour: moved whole rows, the dado's
    # correction ran across the curtain and the counter.)
    far = np.abs(b - wb[:, None, :]).max(2)
    k1 = np.clip((44 - far) / 20, 0, 1)[..., None]
    s = 1 if k == "A" else 0                     # (A's second part came a px to the right)
    for x0, y0, x1, y1 in ((230 + s, 37, 255 + s, 121), (318 + s, 36, 366 + s, 78), (317 + s, 94, 366 + s, 127)):    # the curtain, the cabinet, the counter
        k1[y0:y1 + 1, x0 - OVER:x1 + 1 - OVER] = 0
    b = np.clip(b + (wa - wb)[:, None, :] * k1, 0, 255)
    out = np.concatenate([a[:, :CUT], b[:, CUT - OVER:]], 1).astype(np.uint8)
    n = 13 if k == 'A' else 9
    out[4:n, 92:136] = out[4:n, 314:358]          # (the tube over the desk as the one over the counter)
    base = np.array(Image.open(H / f"medical-flat-{k}.png").convert("RGB"))
    m = RR.pieces_mask((384, 144), [("door-crew", 59, 0)])
    m[flat.F:] = True
    out[m] = base[m]
    return Image.fromarray(out)


if __name__ == "__main__":
    s = Image.new("RGB", (384 * 3, len(sys.argv[1] if len(sys.argv) > 1 else "ABC") * 440), "black")
    for i, k in enumerate(sys.argv[1] if len(sys.argv) > 1 else "ABC"):
        im = room(k)
        im.save(H / f"{k}.png")
        im = im.convert("RGBA")
        flat.pieces(im)
        flat.her(im, (142, True, 0), (191, False, 4), (304, False, 0))
        s.paste(im.resize((1152, 432), 0).convert("RGB"), (0, i * 440))
    s.save(H / f"looks{"-" + sys.argv[1] if len(sys.argv) > 1 else ""}.png")
