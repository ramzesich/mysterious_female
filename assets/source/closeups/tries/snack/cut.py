"""Bumbot's cat sticks (bumbot_5, the snack: 3 on the sheet) cut out of the user's photo onto green: GrabCut from a
rectangle round the pack on the grey counter (the photo at half size), the largest piece, the hang hole (the counter
seen through it) taken out by its grey in its box, so it turns green; then the pack's canvas, its
middle at the canvas's middle, a little margin, 2:3."""
import cv2, numpy as np, sys
W = sys.argv[1] if len(sys.argv) > 1 else "."
c = cv2.imread(W + "/photo.png"); c = cv2.resize(c, (c.shape[1] // 2, c.shape[0] // 2), interpolation=cv2.INTER_AREA)
h, w = c.shape[:2]
m = np.zeros((h, w), np.uint8)
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(c, m, (250, 50, 1190 - 250, 2005 - 50), bgd, fgd, 8, cv2.GC_INIT_WITH_RECT)
fg = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
fg = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
# the hang hole: the counter's grey seen through it, in its box (measured), taken out
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); box = (slice(120, 230), slice(560, 880))
hole = ((hsv[box][..., 1] < 70) & (hsv[box][..., 2] < 170)).astype(np.uint8)
hole = cv2.morphologyEx(hole, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n2, lab2, st2, _ = cv2.connectedComponentsWithStats(hole)
hole = (lab2 == 1 + int(np.argmax(st2[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
fg[box] &= 1 - cv2.dilate(hole, np.ones((3, 3), np.uint8))
ys, xs = np.nonzero(fg); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); print(x0, x1, y0, y1)
green = np.array([110, 160, 100], np.float32); a = fg.astype(np.float32)[..., None]
out = (c.astype(np.float32) * a + green * (1 - a)).astype(np.uint8)
H = int((y1 - y0) * 1.06); Wd = H * 2 // 3
cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
canvas = np.full((H, Wd, 3), (110, 160, 100), np.uint8)
X0, Y0 = cx - Wd // 2, cy - H // 2; sx0, sy0 = max(X0, 0), max(Y0, 0); sx1, sy1 = min(X0 + Wd, w), min(Y0 + H, h)
canvas[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = out[sy0:sy1, sx0:sx1]
cv2.imwrite(W + "/input.png", cv2.resize(canvas, (1024, 1536), interpolation=cv2.INTER_AREA))
cv2.imwrite(W + "/cut-mask.png", fg * 255)
