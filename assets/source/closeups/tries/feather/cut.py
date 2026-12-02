import cv2, numpy as np, sys
W = sys.argv[1]
im = cv2.imread(W + "/bumbot_4_2.png")
s = 4284 / 675
x0, y0, x1, y1 = int(95*s), int(115*s), int(615*s), int(845*s)
c = im[y0:y1, x0:x1]
c = cv2.resize(c, (c.shape[1]*900//c.shape[0], 900), interpolation=cv2.INTER_AREA)
h, w = c.shape[:2]; f = c.astype(np.float32)
bg = cv2.medianBlur(cv2.resize(c, (w//6, h//6), interpolation=cv2.INTER_AREA), 15)
bg = cv2.resize(bg, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32)
d = f.mean(2) - bg.mean(2)
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
yy, xx = np.mgrid[0:h, 0:w]
stick = (hsv[...,1] > 50) & (hsv[...,0] > 8) & (hsv[...,0] < 30)
stick = cv2.morphologyEx(stick.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5,5),np.uint8))
cord = (d < -55).astype(np.uint8)
cord[(xx > 575) | ((yy < 130) & (xx > 320))] = 0
bell = (((xx-476)**2 + (yy-597)**2) < 7**2) & (d > -200)
poly = [(200,155),(260,150),(300,200),(355,290),(330,305),(270,270),(255,330),(250,400),(370,410),(330,470),(380,560),(480,610),(590,660),(585,710),(470,730),(400,720),(300,660),(230,600),(170,560),(110,590),(90,560),(130,500),(160,440),(150,400),(230,410),(235,330),(225,250),(205,190)]
k = 652/220; poly = np.array([[(400 + px/k - 95)*900/730, (580 + py/k - 115)*900/730] for px,py in poly], np.int32)
pm = np.zeros((h,w), np.uint8); cv2.fillPoly(pm, [poly], 1)
pw = cv2.dilate(pm, np.ones((31,31),np.uint8))
feath = ((pm > 0) & (d > 3)) | ((pw > 0) & (d > 12))
pm = pw
feath = cv2.morphologyEx(feath.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3,3),np.uint8))
feath = (feath > 0) & (d > -8) & (pm > 0)
capy = int((580 + 152/k - 115)*900/730)
cord[(pm > 0) & (yy > capy)] = 0
keep = ((stick > 0) | (cord > 0) | bell | (feath > 0)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(keep)
k2 = np.zeros_like(keep)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] >= 40: k2[lab == i] = 1
green = np.array([110, 160, 100], np.float32)
a = k2.astype(np.float32)[..., None]
out = (f*a + green*(1-a)).astype(np.uint8)
cv2.imwrite(W + "/cut2-green.png", out); cv2.imwrite(W + "/cut2-mask.png", k2*255)
cv2.imwrite(W + "/cut2-feathers.png", cv2.resize(out[600:900, 380:641], None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
