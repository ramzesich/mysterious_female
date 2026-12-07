"""Each look's two redrawn parts made one room (2026-12-07): part 2 brought to part 1's colours row by row over the bare wall
between the scale and the door (x 202 to 207), cut at 206; the door by its own pixels and the floor the rough's. Writes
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

OVER, CUT = 176, 206


def room(k):
    a = np.array(Image.open(H / f"{k}-p1.png").convert("RGB")).astype(float)
    b = np.array(Image.open(H / f"{k}-p2.png").convert("RGB")).astype(float)
    wa, wb = np.median(a[:, 202:208], 1), np.median(b[:, 26:32], 1)
    # (Only the wall's own pixels are moved, by how near each is to its row's wall colour: moved whole rows, the dado's
    # correction ran across the curtain and the counter.)
    far = np.abs(b - wb[:, None, :]).max(2)
    k1 = np.clip((44 - far) / 20, 0, 1)[..., None]
    b = np.clip(b + (wa - wb)[:, None, :] * k1, 0, 255)
    out = np.concatenate([a[:, :CUT], b[:, CUT - OVER:]], 1).astype(np.uint8)
    base = np.array(Image.open(H / "medical-flat-D.png").convert("RGB"))
    m = RR.pieces_mask((384, 144), [("door-crew", flat.DOOR, 0)])
    m[flat.F:] = True
    out[m] = base[m]
    return Image.fromarray(out)


if __name__ == "__main__":
    s = Image.new("RGB", (384 * 3, len(sys.argv[1] if len(sys.argv) > 1 else "D") * 440), "black")
    for i, k in enumerate(sys.argv[1] if len(sys.argv) > 1 else "D"):
        im = room(k)
        im.save(H / f"{k}.png")
        im = im.convert("RGBA")
        flat.pieces(im)
        flat.her(im, *flat.HER)
        s.paste(im.resize((1152, 432), 0).convert("RGB"), (0, i * 440))
    s.save(H / f"looks{"-" + sys.argv[1] if len(sys.argv) > 1 else ""}.png")
