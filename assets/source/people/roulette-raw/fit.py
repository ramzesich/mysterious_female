"""The roulette's two at the new table (the user's 7T): the first painting's two set at it, sent once more so that their hands lie on the new wheel and rail. Writes set7t.png (the table and its chairs on green,
128 x 96, the floor's line row 88), send-fit.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "casino")); sys.path.append(str(H.parents[3] / "tools"))
import cut                                                                          # noqa: E402
from place import chair, piece                                                      # noqa: E402 (the casino's)
G = (0, 200, 60); YY, XX = np.mgrid[:96, :128]
def furniture(c, back=True, table=True):
    ch = chair("ivory"); fl = ch.transpose(Image.FLIP_LEFT_RIGHT); t = piece("roulette-ivory", False, 23, 111)
    if back: c.paste(ch, (6, 40), ch); c.paste(fl, (104, 40), fl)
    if table: c.paste(t, (0, 0), t)
    return c
def shifted(im): return im.transform(im.size, Image.AFFINE, (1, 0, 9, 0, 1, 0))
if __name__ == "__main__":
    c = Image.new("RGB", (128, 96), G); furniture(c).save(H / "set7t.png"); c = Image.new("RGB", (128, 96), G); furniture(c, table=False)
    a = cut.rgb(); q = np.array(cut.croupier(a)); q[52:58, 69:74] = q[51, 69:74]; q[50:57, 58:69][q[50:57, 58:69, 3] == 0] = (*a[50, 62], 255); C = shifted(Image.fromarray(q)); c.paste(C, (0, 0), C); furniture(c, back=False)
    h = np.array(C); h[~((YY >= 47) & (XX < 45) & (YY < 53) & (h[..., 0] > 140) & (h[..., 2] < 170) | (YY >= 55) & (XX > 52) & (XX < 61) & (YY < 62))] = 0; h = Image.fromarray(h); c.paste(h, (0, 0), h); L = shifted(cut.lady(a)); c.paste(L, (0, 0), L); c.save(H / "send-fit.png")
