"""Bumbot's owl toy (bumbot_3) cut out of the user's photo onto green: the toy by its saturation (the wall is a pale
grey), the largest piece, its enclosed parts (the eyes' white rings, the stitching) filled; the wall's grey and the
shadow caught between the feathers and the body taken out (low saturation, reached from outside)."""
import cv2, numpy as np, sys
W = sys.argv[1] if len(sys.argv) > 1 else "."
c = cv2.imread(W + "/photo.png"); hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
def fill(fg):
    h, w = fg.shape; ff = fg.copy(); m = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, m, (0, 0), 1)
    return fg | (1 - ff)
def biggest(fg):
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    return (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
s = (hsv[..., 1] > 60).astype(np.uint8)
s = cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
fg = fill(cv2.morphologyEx(biggest(s), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)))
grey = (hsv[..., 1] < 70).astype(np.uint8)
# grey reached from outside the toy: flood the non-toy-or-grey region from the corner
open_ = ((1 - fg) | grey).astype(np.uint8)
h, w = fg.shape; m = np.zeros((h + 2, w + 2), np.uint8); reach = open_.copy() * 0
tmp = open_.copy(); cv2.floodFill(tmp, m, (0, 0), 2); reach = (tmp == 2).astype(np.uint8)
fg = fg & (1 - reach)
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
fg = fill(biggest(fg))
# left of the body (the input's x 228, measured) only the feathers are the toy: their grey is the wall seen through
# them and the shadow caught under them
ys, xs = np.nonzero(fg); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; half = int(max(x1 - x0, y1 - y0) * 0.56)
edge = cx - half + int(228 * 2 * half / 512)
fg[:, :edge] &= (hsv[:, :edge, 1] >= 100).astype(np.uint8)
fg = biggest(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
ys, xs = np.nonzero(fg); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); print(x0, x1, y0, y1)
green = np.array([110, 160, 100], np.float32); a = fg.astype(np.float32)[..., None]
out = (c.astype(np.float32) * a + green * (1 - a)).astype(np.uint8)
cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; half = int(max(x1 - x0, y1 - y0) * 0.56)
canvas = np.full((2 * half, 2 * half, 3), (110, 160, 100), np.uint8)
X0, Y0 = cx - half, cy - half; sx0, sy0 = max(X0, 0), max(Y0, 0); sx1, sy1 = min(cx + half, w), min(cy + half, h)
canvas[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = out[sy0:sy1, sx0:sx1]
cv2.imwrite(W + "/input.png", cv2.resize(canvas, (512, 512), interpolation=cv2.INTER_AREA))
