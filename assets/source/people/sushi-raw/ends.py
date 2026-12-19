"""The trade's two end poses (edits of set-chef.png) on the still's own ground, everything but his arm the still's where it did not change; the open palm's arm five columns shorter: set-palm.png, set-catch.png."""
from pathlib import Path
import numpy as np
from PIL import Image
from still import clean, G
H = Path(__file__).resolve().parent
def end(n):
    a = clean(Image.open(H / f"tries/end-{n}.png")); s = np.array(Image.open(H / "tries/plain/set-chef.png").convert("RGB")); o = s.copy(); o[:55] = a[:55]
    if n == "palm": t = o[38:55, :33].copy(); o[38:55, 5:38] = t; o[38:55, :5] = G
    return o.astype(np.uint8)
if __name__ == "__main__":
    for n in ("palm", "catch"): Image.fromarray(end(n)).save(H / f"tries/plain/set-{n}.png")
    o = Image.new("RGB", (1152, 576)); [o.paste(Image.open(H / f"tries/plain/set-{n}.png").resize((576, 576), 0), (k * 576, 0)) for k, n in enumerate(("palm", "catch"))]; o.save(H / "tries/sets.png")
