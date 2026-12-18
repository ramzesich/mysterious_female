"""The two grills' people (tries/crisp-left-s11.png, crisp-right-s11.png) on one clean green, their blends off the outlines: still-left.png, still-right.png (176 x 128, the grill's middle at x 88: room px = x + 75, the right grill 240 on). The counter in them is the generator's: the room has its own."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
G = (0, 200, 60); K = (12, 12, 16)
def clean(im):
    a = np.array(im.convert("RGB")).astype(int); d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); g = d > 70; t = ~g & (d > 8); a[t] = np.minimum(a[t], np.maximum(a[t, 0], a[t, 2])[:, None]); a[g] = G; return a
def still(side):
    a = clean(Image.open(H / f"tries/crisp-{side}-s11.png"))
    if side == "left": a = np.concatenate((np.full((7, 176, 3), G), a[:109], a[116:]), 0); a[126:][a[126:].min(-1) > 110] = G      # (seven rows out of their shins and their chairs' legs: the generated counter stood as much higher than the room's)
    else:                                                                                # (the young man's fringe, curled round his eye like goggles, combed back; a grey patch on her cheek)
        I = {"S": (250, 208, 174), "H": (214, 154, 72), "B": (140, 88, 50), "K": K, ".": G}
        for y, r in {72: "HHHHHHK.", 73: "HHHHHK..", 74: "HSBBSK..", 75: "SSSKSK..", 76: "SSSKSK..", 77: "SSSSSK..", 78: "SSSSSSK.", 79: "SSSSSSK.", 80: "SSSSSK.."}.items():
            for i, c in enumerate(r): a[y, 24 + i] = I[c]
        a[71:73, 143] = I["S"]
    return a.astype(np.uint8)
def painted(side):
    """The stills as they are used: the plain ones repainted in the style of Cagney's couple (tries/paint-*-s3.png, its picture the reference; the user: "I like the Cagney's couple style")."""
    a = clean(Image.open(H / f"tries/paint-{side}-s3.png")); return a.astype(np.uint8)
BOX = {"girl": ("left", 0, 48, 72, 128), "dad": ("left", 104, 48, 176, 128), "chefm": ("left", 44, 26, 132, 114), "lanky": ("right", 0, 48, 72, 128), "strong": ("right", 104, 48, 176, 128), "chefw": ("right", 44, 26, 132, 114)}
if __name__ == "__main__":
    for s in ("left", "right"): Image.fromarray(painted(s)).save(H / f"still-{s}.png"); Image.fromarray(still(s)).save(H / f"tries/plain-{s}.png")
    for n, (side, *b) in BOX.items(): Image.open(H / f"still-{side}.png").crop(b).save(H / f"set-{n}.png")
