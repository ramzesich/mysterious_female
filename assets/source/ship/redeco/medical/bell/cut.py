"""The Medical Center's desk bell (plan-the-rest §7j, 2026-12-07): cut from the inpainted try s5 by what differs from the
desk (base.png), its button made one px wide over the dome's middle; 9 x 7 px, its foot on the desk's top:
desk-bell.png here. **The game's is the user's Paint edit of it, desk-bell-by-hand.png**; and struck, from theirs,
desk-bell-down.png."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
OUT = H.parents[3] / "things"
a = np.array(Image.open(H / "base.png").convert("RGB")).astype(int)
b = np.array(Image.open(H / "s5.png").convert("RGBA")).astype(int)
m = np.abs(a - b[..., :3]).max(2) > 24
b[~m] = 0
b[..., 3] = np.where(m, 255, 0)
b[41, 55] = 0
up = b[40:47, 50:59].astype(np.uint8)
Image.fromarray(up).save(H / "desk-bell.png")
# The bell struck: the user's own bell (their Paint edit, never written), its button a row down.
hand = np.array(Image.open(OUT / "desk-bell-by-hand.png").convert("RGBA"))
hand[(hand[..., :3] == (255, 0, 255)).all(2)] = 0
ys, xs = np.nonzero(hand[..., 3])
hand = hand[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
hand[1] = hand[0]
hand[0] = 0
Image.fromarray(hand).save(OUT / "desk-bell-down.png")
