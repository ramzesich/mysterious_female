"""Key the green ground out of the owl's tries: the ground's colours (near (100,160,110)) reached from the edge; the
feathers' own greens, darker and bluer, kept. Prints the pieces, the enclosed holes and the greens left."""
import numpy as np, cv2, sys
from PIL import Image
for n in sys.argv[1:]:
    a = np.array(Image.open(n + "-raw.png").convert("RGBA")).astype(int)
    rgb = a[..., :3]; d = np.abs(rgb - [100, 160, 110]).sum(-1)
    near = ((d < 70) | (a[..., 3] == 0)).astype(np.uint8)
    h, w = near.shape; pad = np.pad(near, 1, constant_values=1)
    m = np.zeros((h + 4, w + 4), np.uint8); t = pad.copy(); cv2.floodFill(t, m, (0, 0), 2)
    bg = (t[1:-1, 1:-1] == 2)
    a[bg, 3] = 0; a[~bg, 3] = 255
    fg = (~bg).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=4)
    holes = cv2.connectedComponents((1 - fg).astype(np.uint8), connectivity=4)[0] - 2
    left = int(((d < 70) & ~bg).sum())
    ys, xs = np.nonzero(fg)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(a.astype(np.uint8)).save(n + ".png")
    print(n, "size", a.shape[1], a.shape[0], "pieces", sorted(st[1:, 4].tolist(), reverse=True)[:6], "holes", holes, "greens left", left)
