"""The roulette's two as they are in the game, at the new table (128 x 96, the floor's line row 88, as set7t.png): `croupier()` (tries/fit-s11.png, her arm at the wheel from tries/fit-s3.png; what the table hides of
her left out, so that she is drawn over it with her hands on it), `lady()` (the first painting's, cut.py). Writes first.png, the clips' first frame."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from fit import H, G, furniture, shifted, cut
Y, X = np.mgrid[:96, :128]; rgb = lambda p: np.array(Image.open(H / p).convert("RGB")).astype(int)
def croupier():
    a, b, s = rgb("tries/fit-s11.png"), rgb("tries/fit-s3.png"), rgb("set7t.png"); furn = np.abs(s - np.array(G)).sum(-1) > 0; furn[:47, 36:52] = False
    def green(q): return q[..., 1] - np.maximum(q[..., 0], q[..., 2]) > 22
    skin = lambda q: (q[..., 0] > 150) & (q[..., 2] > 85) & (q[..., 0] > q[..., 2] + 40) & (q[..., 1] < q[..., 0] - 35)
    m = ~green(a) & (X > 44) & (X < 73) & (Y < 57) & ~furn; m &= (X > 50) | (Y < 47) & (X > 48) | (Y < 39)
    m |= skin(a) & (X > 59) & (X < 70) & (Y > 53) & (Y < 59)
    arm = ~green(b) & (X > 35) & (X < 49) & (Y > 34) & (Y < 48) & ((b.min(-1) > 110) | skin(b) | (np.ptp(b, axis=-1) < 45) & (b[..., 2] >= b[..., 1])) ; a[arm] = b[arm]
    m[39:, :49] = False; m |= arm
    legs = ~green(a) & (X > 43) & (X < 74) & (Y > 73) & (Y < 88) & ~furn; m |= legs
    for y in (73, 72, 71): a[y] = np.where(legs[75][:, None], a[75], a[y]); m[y] |= legs[75] & ~furn[y]
    t = m & (a[..., 1] > np.maximum(a[..., 0], a[..., 2])); a[t] = a[t].min(-1, keepdims=True)
    return Image.fromarray(np.dstack((a, m * 255)).astype(np.uint8), "RGBA")
def lady(): return shifted(cut.lady(cut.rgb()))
def together(C=None, L=None, bg=G):
    c = Image.new("RGB", (128, 96), bg); furniture(c)
    for p in (C or croupier(), L or lady()): c.paste(p, (0, 0), p)
    return c
def flat():
    """The table and its chairs one flat green, the wheel as it is: what their clips are made at (the furniture's own pixels would come into their clothes)."""
    s = np.array(Image.open(H / "set7t.png").convert("RGB")); m = (s != np.array(G)).any(-1); w = m & (X > 28) & (X < 57) & (Y > 40) & (Y < 55) & ~((Y > 53)); s[m & ~w] = (0, 140, 42); return Image.fromarray(s)
def alone(p): c = flat(); c.paste(p, (0, 0), p); return c
if __name__ == "__main__": together().save(H / "first.png"); flat().save(H / "flat.png"); alone(croupier()).save(H / "croupier.png"); alone(lady()).save(H / "lady.png"); together(bg=(165, 41, 58)).resize((1280, 960), 0).save(sys.argv[1] if len(sys.argv) > 1 else H / "look.png")
