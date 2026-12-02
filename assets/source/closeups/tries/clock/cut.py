"""Her Casio travel alarm clock (bumbusik, in the bookmark's place: 10 on the sheet) cut out of the user's photo onto
green: GrabCut inside a band round the clock's outline (a rounded quadrilateral measured on the photo at a quarter size:
corners 238,236 / 645,236 / 636,630 / 246,630, radius 28), its face sure, outside the band sure background; then the
clock's canvas, a little margin, square."""
import cv2, numpy as np, sys
W = sys.argv[1] if len(sys.argv) > 1 else "."
c = cv2.imread(W + "/photo.png"); h, w = c.shape[:2]; S = 4
quad = np.array([(238, 236), (645, 236), (636, 630), (246, 630)], np.float32) * S
def rounded(q, r, grow=0):
    m = np.zeros((h, w), np.uint8)
    cx, cy = q[:, 0].mean(), q[:, 1].mean()
    q = np.array([(x + np.sign(x - cx) * grow, y + np.sign(y - cy) * grow) for x, y in q], np.float32)
    cv2.fillPoly(m, [q.astype(np.int32)], 1)
    k = int(2 * r) | 1
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
outer, inner = rounded(quad, 28 * S, 14 * S), rounded(quad, 28 * S, -14 * S)
m = np.full((h, w), cv2.GC_BGD, np.uint8); m[outer == 1] = cv2.GC_PR_BGD; m[rounded(quad, 28 * S) == 1] = cv2.GC_PR_FGD; m[inner == 1] = cv2.GC_FGD
small = cv2.resize(c, (w // 2, h // 2), interpolation=cv2.INTER_AREA); ms = cv2.resize(m, (w // 2, h // 2), interpolation=cv2.INTER_NEAREST)
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(small, ms, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
fg = ((ms == cv2.GC_FGD) | (ms == cv2.GC_PR_FGD)).astype(np.uint8)
fg = cv2.resize(fg, (w, h), interpolation=cv2.INTER_NEAREST)
n, lab, st, _ = cv2.connectedComponentsWithStats(fg); fg = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
ys, xs = np.nonzero(fg); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); print(x0, x1, y0, y1)
green = np.array([110, 160, 100], np.float32); a = fg.astype(np.float32)[..., None]
out = (c.astype(np.float32) * a + green * (1 - a)).astype(np.uint8)
side = int(max(x1 - x0, y1 - y0) * 1.08); cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
canvas = np.full((side, side, 3), (110, 160, 100), np.uint8)
X0, Y0 = cx - side // 2, cy - side // 2
canvas[:, :] = out[Y0:Y0 + side, X0:X0 + side]
cv2.imwrite(W + "/input.png", cv2.resize(canvas, (1536, 1536), interpolation=cv2.INTER_AREA))
cv2.imwrite(W + "/cut-mask.png", fg * 255)
