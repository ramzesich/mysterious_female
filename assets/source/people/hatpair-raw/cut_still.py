"""Takes the couple off the green and the furniture the generator redrew: gen/sit-N.png -> still/her-N.png, him-N.png (144 x 80, transparent)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
bare = np.array(Image.open(HERE / "bare-arm.png").convert("RGB")).astype(int)
furn = nd.binary_dilation((bare != bare[0, 0]).any(-1), iterations=2)
DARK = (46, 34, 47)
for n in sys.argv[1:] or ("1", "2", "3"):
    a = np.array(Image.open(HERE / f"gen/sit-{n}.png").convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = (g > r + 45) & (g > b + 45) & (b < 0.6 * g)   # (his shirt is teal: as much blue as green)
    sat = a.max(-1) - a.min(-1)
    # (the furniture's browns and creams: low in saturation, red over green over blue)
    wood = furn & (r >= g - 2) & (g >= b) & (sat < 62) & (r > 80) & (r - g < 26)
    # (his white shoes are whiter than the table's cream; the same white on the seats is the chairs' slats)
    rows = np.arange(80)[:, None]
    wood &= ~((r > 205) & (b > 198) & (rows > 62))
    wood |= furn & (sat < 62) & (r > 150) & (r >= b) & (r - g < 26) & (rows > 53) & (rows < 60)
    tinge = (g > r + 12) & (b < 0.7 * g) & ~green
    keep = ~green & ~wood
    out = np.zeros((80, 144, 4), np.uint8)
    out[..., :3] = a
    out[tinge & (a.sum(-1) < 260), :3] = DARK
    keep &= ~(tinge & (a.sum(-1) >= 260))
    lab, k = nd.label(keep, np.ones((3, 3)))
    size = nd.sum(keep, lab, range(1, k + 1))
    for i, s in enumerate(size, 1):
        ys, xs = np.where(lab == i)
        if s < 14 or np.ptp(xs) < 3:   # (specks; slivers of a chair's leg)
            keep[lab == i] = False
    # (what their outlines enclose is theirs, unless it is the ground)
    fill = nd.binary_fill_holes(keep) & ~keep & ~green
    hl, hk = nd.label(fill)
    for i in range(1, hk + 1):
        if (hl == i).sum() <= 12:
            keep |= hl == i
    out[..., 3] = keep * 255
    lab, k = nd.label(keep, np.ones((3, 3)))
    for who, lo, hi in (("her", 0, 72), ("him", 72, 144)):
        o = out.copy()
        o[:, :lo, 3] = 0
        o[:, hi:, 3] = 0
        Image.fromarray(o).save(HERE / f"still/{who}-{n}.png")
        print(n, who, Image.fromarray(o).getbbox())
