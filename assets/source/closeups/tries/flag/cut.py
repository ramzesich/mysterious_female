"""Her little flag of Ukraine (bumbusik_1, 9 on the sheet) cut out of the user's photo onto green, by rule: the cloth by
its saturation (the largest piece, the shield's white rim and whatever it encloses filled); the white sleeve and stick by
their brightness over the wall's in their column (x 400 to 570, measured; the wall's mean taken per row beside it); the
gold ball on top as its circle (measured, 430, 1675, r 76). The stick runs out of the photo at its bottom edge."""
import cv2, numpy as np, sys
W = sys.argv[1] if len(sys.argv) > 1 else "."
c = cv2.imread(W + "/photo.png"); h, w = c.shape[:2]
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); grey = c.mean(2)
def biggest(fg):
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    return (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
def fill(fg):
    ff = fg.copy(); m = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, m, (w - 1, h - 1), 1)
    return fg | (1 - ff)
cloth = (hsv[..., 1] > 70).astype(np.uint8); cloth[:1300] = 0
cloth = biggest(cv2.morphologyEx(cloth, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)))
cloth = fill(cv2.morphologyEx(cloth, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)))
stick = np.zeros((h, w), np.uint8)
for y in range(1700, h):
    wall = grey[y, 650:800].mean()
    stick[y, 400:570] = grey[y, 400:570] > wall + 14
stick = cv2.morphologyEx(stick, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
stick = cv2.morphologyEx(stick, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
ball = np.zeros((h, w), np.uint8); cv2.circle(ball, (430, 1675), 76, 1, -1)
fg = biggest(cloth | stick | ball)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
ys, xs = np.nonzero(fg); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); print(x0, x1, y0, y1)
green = np.array([110, 160, 100], np.float32); a = fg.astype(np.float32)[..., None]
out = (c.astype(np.float32) * a + green * (1 - a)).astype(np.uint8)
m = 80; H = y1 - y0 + 2 * m; Wd = x1 - x0 + 2 * m
canvas = np.full((H, Wd, 3), (110, 160, 100), np.uint8)
canvas[m:m + y1 - y0 + 1, m:m + x1 - x0 + 1] = out[y0:y1 + 1, x0:x1 + 1]
cv2.imwrite(W + "/input.png", cv2.resize(canvas, (round(Wd * 1600 / H), 1600), interpolation=cv2.INTER_AREA))
cv2.imwrite(W + "/cut-mask.png", fg * 255)
print("canvas", Wd, H)
