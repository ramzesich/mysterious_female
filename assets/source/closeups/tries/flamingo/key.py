"""Key the green ground out of the flamingo's tries: the ground's colours (near (100,160,110)) and every green
pixel anywhere (none of the toy's own colours is green; the ground shows between its legs too). Prints the pieces, the enclosed holes and the greens left."""
import numpy as np, cv2, sys
from PIL import Image
for n in sys.argv[1:]:
    a = np.array(Image.open(n + "-raw.png").convert("RGBA")).astype(int)
    rgb = a[..., :3]; d = np.abs(rgb - [100, 160, 110]).sum(-1)
    # (the toy has no green: every green pixel is the ground, also between the legs, where it is enclosed; the redraw
    # drew the ground a brighter green)
    near = (((rgb[..., 1] > rgb[..., 0] + 25) & (rgb[..., 1] > rgb[..., 2] + 10)) | (a[..., 3] == 0)).astype(np.uint8)
    h, w = near.shape; pad = np.pad(near, 1, constant_values=1)
    m = np.zeros((h + 4, w + 4), np.uint8); t = pad.copy(); cv2.floodFill(t, m, (0, 0), 2)
    bg = (t[1:-1, 1:-1] == 2) | (near == 1)
    a[bg, 3] = 0; a[~bg, 3] = 255
    fg = (~bg).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=4)
    holes = cv2.connectedComponents((1 - fg).astype(np.uint8), connectivity=4)[0] - 2
    left = int(((d < 70) & ~bg).sum())
    ys, xs = np.nonzero(fg)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(a.astype(np.uint8)).save(n + ".png")
    print(n, "size", a.shape[1], a.shape[0], "pieces", sorted(st[1:, 4].tolist(), reverse=True)[:6], "holes", holes, "greens left", left)
