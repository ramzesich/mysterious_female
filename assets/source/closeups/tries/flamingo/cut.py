"""Bumbot's flamingo (bumbot_2) cut out of the user's photo onto green: the toy by its warmth (red over blue; the wall is
a little warm, the shelf neutral), the largest piece with its enclosed parts filled; the beak, dark grey, added by its
darkness next to the head; the shelf seen between the legs taken out (neutral, under the body's middle)."""
import cv2, numpy as np, sys
W = sys.argv[1] if len(sys.argv) > 1 else "."
c = cv2.imread(W + "/photo.png"); c = cv2.resize(c, (c.shape[1] // 3, c.shape[0] // 3), interpolation=cv2.INTER_AREA)
h, w = c.shape[:2]
b, g, r = [c[..., i].astype(int) for i in range(3)]
warm = ((r - b) > 22).astype(np.uint8)
warm = cv2.morphologyEx(warm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
def biggest(fg):
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    return (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
def fill(fg):
    ff = fg.copy(); m = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, m, (0, 0), 1); return fg | (1 - ff)
fg = biggest(warm)
# the beak: dark (all channels under 110) in the head's box
dark = ((r < 110) & (g < 110) & (b < 110)).astype(np.uint8)
box = np.zeros_like(dark); box[500:820, 620:820] = 1
fg = fg | (dark & box)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
fg = fill(biggest(fg))
# the shelf seen between the legs (enclosed by them, so filled above): neutral pixels under the body's middle
neutral = ((r - b) < 23).astype(np.uint8)
low = np.zeros_like(fg); low[1350:, :] = 1
fg = fg & (1 - (neutral & low))
fg = biggest(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
# and the thin bits left there (the label's stub under the tail, a shadow at the legs' join): opened away below the body
opened = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((13, 13), np.uint8))
fg[1350:] = opened[1350:]
fg = biggest(fg)
np.save(W + "/mask.npy", fg)
ys, xs = np.nonzero(fg); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); print("box", x0, x1, y0, y1)
green = np.array([110, 160, 100], np.float32); a = fg.astype(np.float32)[..., None]
out = (c.astype(np.float32) * a + green * (1 - a)).astype(np.uint8)
cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; half = int(max(x1 - x0, y1 - y0) * 0.56)
canvas = np.full((2 * half, 2 * half, 3), (110, 160, 100), np.uint8)
X0, Y0 = cx - half, cy - half; sx0, sy0 = max(X0, 0), max(Y0, 0); sx1, sy1 = min(cx + half, w), min(cy + half, h)
canvas[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = out[sy0:sy1, sx0:sx1]
cv2.imwrite(W + "/input.png", cv2.resize(canvas, (512, 512), interpolation=cv2.INTER_AREA))
