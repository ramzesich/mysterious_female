"""Bumbot's robot car (bumbot_6) cut out of the user's photo onto green: GrabCut with hand-set sure parts."""
import cv2, numpy as np, sys
W = sys.argv[1]
c = cv2.imread(W + "/crop.png"); c = cv2.resize(c, (804, 900), interpolation=cv2.INTER_AREA)
h, w = c.shape[:2]
m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
# sure background: the wall over the body, the wall right of the feathers, the table under the car, the edges
m[:360, :520] = cv2.GC_BGD; m[:40, :] = cv2.GC_BGD; m[:, :22] = cv2.GC_BGD; m[:560, 770:] = cv2.GC_BGD
m[790:, :] = cv2.GC_BGD; m[740:, :40] = cv2.GC_BGD; m[700:, 640:] = cv2.GC_BGD
# probable foreground: the feathers and the wand
cv2.rectangle(m, (540, 220), (740, 500), cv2.GC_PR_FGD, -1)
# sure foreground: the body, the wheel, the wand's clip and stem
cv2.rectangle(m, (90, 430), (540, 690), cv2.GC_FGD, -1)
cv2.circle(m, (460, 620), 140, cv2.GC_FGD, -1)
cv2.line(m, (560, 390), (640, 100), cv2.GC_FGD, 10)
cv2.rectangle(m, (630, 70), (685, 210), cv2.GC_FGD, -1)
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(c, m, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
fg = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
fg = (lab == big).astype(np.uint8)
# The white body against the white wall is set by its own outline (GrabCut lost its top); the wheel by its circle;
# GrabCut's own cut kept only for the wand and the feathers, inside their outline.
shape = np.zeros((h, w), np.uint8)
body = np.array([(35, 600), (40, 540), (60, 480), (95, 425), (150, 393), (230, 383), (500, 380), (540, 395), (560, 430),
                 (565, 480), (560, 700), (300, 715), (80, 715), (50, 690), (38, 650)], np.int32)
cv2.fillPoly(shape, [body], 1)
cv2.ellipse(shape, (172, 722), (18, 20), 0, 0, 360, 1, -1)
cv2.circle(shape, (460, 618), 157, 1, -1)
plume = np.array([(540, 230), (610, 215), (700, 200), (745, 280), (760, 400), (730, 470), (680, 500), (600, 480),
                  (550, 450), (520, 410)], np.int32)
top = np.zeros((h, w), np.uint8); cv2.fillPoly(top, [plume], 1); top[:230, 540:720] = 1
fg = shape | (fg & top)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
green = np.array([110, 160, 100], np.float32)
a = fg.astype(np.float32)[..., None]
out = (c.astype(np.float32) * a + green * (1 - a)).astype(np.uint8)
cv2.imwrite(W + "/cut-green.png", out); cv2.imwrite(W + "/cut-mask.png", fg * 255)
