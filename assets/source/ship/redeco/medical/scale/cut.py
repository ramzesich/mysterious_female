"""The Medical Center's scale as a piece of its own (so that it pulses where E would act): its pixels cut out of the room's picture
(../D.png) and laid back over them, 36 x 63 px from x 166: assets/source/things/med-scale.png. Its needle is the game's."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
a = np.array(Image.open(H.parent / "D.png").convert("RGB")).astype(int)
m = np.zeros(a.shape[:2], bool)
for y in range(65, 82):                                      # the dial: from its first pixel off the wall to its last
    off = np.nonzero(np.abs(a[y, 165:187] - (233, 231, 228)).max(1) > 34)[0] + 165
    off = off[(off >= 166) & (off <= 184)]
    if len(off):
        m[y, off.min():off.max() + 1] = True
m[82:123, 173:178] = True                                    # the column
m[123, 172:202] = np.abs(a[123, 172:202] - (0x5e, 0x6d, 0x87)).max(1) > 0
m[124:128, 171:202] = True                                   # the platform
out = np.dstack([a, np.where(m, 255, 0)]).astype(np.uint8)[65:128, 166:202]
out[out[..., 3] == 0] = 0
Image.fromarray(out).save(H.parents[3] / "things" / "med-scale.png")
