"""Run: python cut.py <dir with photo.png, bumbot_1.heic converted>.

Bumbot's rattle ball (bumbot_1) cut out of the user's photo onto green: the ball by its saturation, its slots kept
(what shows through them is the ball's inside), a circle fitted to the outline; the floor's shadow left out."""
import cv2, numpy as np, sys
W = sys.argv[1]
c = cv2.imread(W + "/photo.png")
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
sat = (hsv[..., 1] > 90).astype(np.uint8)
sat = cv2.morphologyEx(sat, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(sat)
big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
pts = np.argwhere(lab == big)[:, ::-1].astype(np.float32)
# (the outline measured row by row at saturation 90 to 150: left 1332, right 2693, top 1095, bottom 2460;
# a fitted circle took in the floor's yellow reflection)
cx, cy, r = 2013, 1778, 682
print("circle", cx, cy, r)
h, w = c.shape[:2]
m = np.zeros((h, w), np.uint8)
cv2.circle(m, (int(round(cx)), int(round(cy))), int(r), 1, -1)
green = np.array([110, 160, 100], np.float32)
a = m.astype(np.float32)[..., None]
out = (c.astype(np.float32) * a + green * (1 - a)).astype(np.uint8)
pad = int(r * 1.3)
x0, y0 = int(cx) - pad, int(cy) - pad
crop = out[y0:y0 + 2 * pad, x0:x0 + 2 * pad]
crop = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_AREA)
cv2.imwrite(W + "/input.png", crop)
