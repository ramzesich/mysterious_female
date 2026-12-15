"""Takes the reader off the green and the furniture: what differs from bare.png, the
green-tinged outline put on a dark grey. gen/sit-N.png -> still/sit-N.png (112 x 80, transparent)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
bare = np.array(Image.open(HERE / "bare.png").convert("RGB")).astype(int)
arm = np.array(Image.open(HERE / "bare-arm.png").convert("RGB")).astype(int)
(HERE / "still").mkdir(exist_ok=True)
DARK = (46, 34, 47)
for n in sys.argv[1:] or ("4", "5", "6"):
    a = np.array(Image.open(HERE / f"gen/sit-{n}.png").convert("RGB")).astype(int)
    ground = a[2, 2]
    furn = (bare != bare[0, 0]).any(-1)
    out = np.zeros((80, 112, 4), np.uint8)
    for y in range(80):
        for x in range(112):
            c = a[y, x]
            r, g, b = c
            if np.abs(c - ground).sum() < 60 or (g > r + 45 and g > b + 30):
                continue
            if furn[y, x] and min(np.abs(c - bare[y, x]).sum(), np.abs(c - arm[y, x]).sum()) < 90:
                continue
            if g > r + 12 and g > b + 4:
                c = DARK
            out[y, x] = (*c, 255)
    # (furniture redrawn a shade off: its own colours, loose specks)
    lab = np.zeros((80, 112), int)
    k = 0
    for y in range(80):
        for x in range(112):
            if out[y, x, 3] and not lab[y, x]:
                k += 1
                st, pts = [(y, x)], []
                lab[y, x] = k
                while st:
                    p, q = st.pop()
                    pts.append((p, q))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            u, v = p + dy, q + dx
                            if 0 <= u < 80 and 0 <= v < 112 and out[u, v, 3] and not lab[u, v]:
                                lab[u, v] = k
                                st.append((u, v))
                if len(pts) < 10:
                    for p, q in pts:
                        out[p, q] = 0
    # (slivers of the chair's wood under her, its leg and slats)
    for y in range(55, 73):
        for x in range(40, 60):
            r, g, b = [int(v) for v in out[y, x, :3]]
            if r > g > b and r - b > 25 and r < 190:
                out[y, x] = 0
    Image.fromarray(out).save(HERE / f"still/sit-{n}.png")
    print(n, int((out[..., 3] > 0).sum()))
