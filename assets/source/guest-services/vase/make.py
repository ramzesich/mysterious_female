"""Guest Services' second letter, a child's birthday drawing (the user's photo of it, 2026-12-18), as the game's pixels: `../letter-vase.png`.

    python assets/source/guest-services/vase/make.py

By rule from the photo (`reference/letters/vase.jpg`, git-ignored, never committed or sent anywhere): its light evened out, the crayon's colours
brought to forty, the paper to one; the writing, the stems and three of the flowers traced over the photo stroke by stroke (px of the photo
less its top 24 rows) and drawn a pixel wide, the crossed-out letters as they are.
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
im = cv2.imread(str(ROOT / 'reference/letters/vase.jpg')).astype(np.float32)/255
im = im[24:2000, 0:1494]
H,W = im.shape[:2]
# the paper's own light: where it is bare (pale, little colour), fitted smoothly over the sheet
mx, mn = im.max(2), im.min(2)
lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
loc = cv2.dilate(cv2.GaussianBlur(lum,(0,0),4), np.ones((61,61)))
bare = ((mx-mn)/(mx+1e-3) < .16) & (lum > loc*.9)
yy,xx = np.mgrid[0:H,0:W]; X = xx/W*2-1; Y = yy/H*2-1
P = lambda x,y: np.stack([x**i*y**j for i in range(7) for j in range(7-i)],-1)
idx = np.argwhere(bare); idx = idx[np.random.default_rng(1).choice(len(idx), 60000)]
def fit(t):
    A = P(X[idx[:,0],idx[:,1]], Y[idx[:,0],idx[:,1]]); w = np.ones(len(idx))
    b = t[idx[:,0],idx[:,1]]
    for _ in range(8):
        c = np.linalg.lstsq(A*w[:,None], b*w, rcond=None)[0]; r = b-A@c
        w = np.where(r<0, .35, 1)/(1+np.abs(r)/.04)
    return (P(X,Y)@c)
light = np.stack([np.clip(fit(cv2.GaussianBlur(im[...,k],(0,0),3)), .12, 1) for k in range(3)],-1)
# near the frame (top and right) its shadow falls quicker than that: the row's and the column's own
flat = im/light
g = flat.max(2)
col = np.array([np.percentile(g[200:1900,x],75) for x in range(W)]); row = np.array([np.percentile(g[y,100:1400],75) for y in range(H)])
cx = np.ones(W); cx[W-70:] = np.clip(cv2.GaussianBlur(col[None],(0,0),2)[0][W-70:]/col[W-120:W-70].mean(),.2,1)
cy = np.ones(H); cy[:60] = np.clip(cv2.GaussianBlur(row[None],(0,0),2)[0][:60]/row[60:110].mean(),.2,1)
flat = np.clip(flat/(cx[None,:,None]*cy[:,None,None]),0,1.15)
f = flat[...,::-1].astype(np.float32).copy(order='C')
H,W = f.shape[:2]; h = 250; K = h/H; w = round(W*K); M = 4
f = np.clip(f*.96,0,1); u8 = (f*255).astype(np.uint8)
INK, FAINT = (78,42,78), (150,122,152)
T = lambda s: [tuple(map(float,p.split(','))) for p in s.split()]
WORDS = """652,17 640,14 628,18 617,31 612,48 618,62 636,70 650,67 661,58
677,34 688,12 696,0 700,8 708,36
654,37 690,39 733,43
768,-2 770,35 770,76
769,30 813,28
815,-2 813,28 810,61
854,-1 841,16 834,40 838,64 851,77 865,72 877,50 876,30 866,8 856,-1
886,74 888,56 899,30 909,2 917,22 924,48
924,48 927,22 936,5 939,30 940,66
1048,0 1040,30 1036,68
1048,0 1065,1 1078,13 1070,32 1050,42 1038,40
1102,2 1096,20 1092,45 1095,68 1104,78 1116,72 1121,55 1116,25 1105,2
1209,50 1210,77
1234,-2 1234,40 1268,36 1269,0 1234,-2
1268,36 1293,46 1284,78
1345,10 1318,8 1313,50 1316,95 1338,97
1314,51 1342,52
1381,8 1380,60 1382,104
1380,52 1406,55
1405,3 1406,55 1404,104
1434,14 1436,60 1434,110
1436,62 1480,60
1436,14 1460,14 1480,26 1481,60 1478,112 1440,116
1415,122 1410,145 1402,177
1402,177 1439,133
1440,132 1436,155 1429,180
1481,135 1466,143 1468,153 1480,153
1481,135 1480,155 1472,182
1478,155 1452,180
392,1394 410,1355 429,1315 445,1355 462,1395
504,1311 491,1350 483,1400
492,1351 533,1349
560,1299 574,1308 577,1335 573,1370 556,1393 537,1398 530,1380 533,1340 545,1308 560,1299
676,1277 621,1280 610,1330 602,1388
612,1320 640,1317 665,1328 677,1345 670,1372 650,1385 620,1389 602,1390
709,1282 695,1335 679,1393
679,1393 750,1300
752,1282 745,1335 735,1394
786,1379 790,1335 798,1267
798,1270 815,1318 828,1338
828,1338 858,1270
858,1270 845,1320 833,1396
914,1272 902,1275 880,1308 866,1345 860,1380 867,1409 885,1403 908,1370 919,1330 920,1290 914,1272
946,1325 942,1365 938,1404
938,1404 990,1325
990,1328 988,1370 985,1404
951,1296 978,1298
315,1475 305,1460 287,1456 263,1475 249,1503 254,1533 279,1548 307,1541 319,1522
396,1462 353,1456 347,1500 342,1540 390,1539
345,1504 385,1502
466,1468 455,1447 435,1446 415,1462 404,1490 402,1520 411,1548 430,1563 447,1555 460,1520
482,1449 552,1453
528,1450 524,1500 518,1550
606,1430 595,1490 579,1543
606,1430 626,1419 645,1427 661,1443 648,1470 625,1486 597,1492
695,1427 682,1490 673,1550
673,1550 741,1427
741,1427 730,1500 723,1573
773,1418 772,1470 776,1490 795,1487 838,1459
846,1416 835,1460 825,1520 812,1572
890,1427 888,1480 886,1551
932,1440 889,1482 940,1552
1053,1432 1005,1427 985,1500 966,1567 1038,1560
987,1501 1040,1500
237,1580 236,1645
236,1645 272,1580
272,1580 273,1642
310,1571 303,1600 294,1648
310,1571 330,1574 342,1588 330,1601 310,1609
372,1559 355,1572 350,1600 353,1630 370,1646 388,1638 392,1600 387,1570 372,1559
425,1567 422,1605 438,1611 468,1568
455,1590 440,1625 420,1650
493,1568 493,1642
530,1570 497,1600 535,1650
607,1567 552,1567 552,1650 603,1648
552,1611 585,1609
200,1692 194,1715 200,1742 213,1753 228,1746 237,1720 232,1695 215,1685 200,1692
246,1696 296,1697
270,1697 269,1748
408,1678 425,1676 435,1692 428,1712 416,1718
416,1720 445,1728 452,1744 440,1762 416,1772
493,1672 492,1766
492,1766 532,1676
532,1676 527,1762
557,1672 557,1758
557,1710 592,1710
593,1668 591,1750
645,1640 630,1665 623,1710 626,1748 637,1758 652,1740 661,1700 657,1660 645,1640
702,1655 696,1698 720,1700
741,1660 720,1705 698,1755
773,1650 765,1700 753,1745
805,1640 768,1690 797,1735
849,1632 835,1690 817,1738
817,1738 884,1640
884,1640 870,1690 857,1735"""
LIGHTLY = """189,1783 205,1775 220,1790 225,1812
240,1880 212,1875 190,1895 180,1920 185,1942 205,1942 230,1920 242,1895 240,1880"""
STEMS = """368,215 379,275 398,400 411,520 418,636
590,230 573,310 545,430 518,545 498,636
730,240 725,320 721,420 718,520 724,636
1005,345 925,480 828,645"""
OUTLINE = """972,945 1010,1056 1060,1146 1125,1221 1200,1306 1250,1396 1285,1486
250,911 215,1036 165,1136 98,1216 50,1285 0,1356"""
FLOWERS = [((365,188),(84,96,104),(168,186,194),"310,104 370,95 429,112 470,150 482,215 474,280 415,305 327,296 280,280 265,226 270,176"),
           ((598,203),(122,74,42),(232,180,138),"535,167 567,138 624,128 668,160 700,206 681,266 641,292 592,306 546,306 520,250"),
           ((735,222),(124,114,122),(198,190,196),"700,135 738,128 785,155 805,187 818,238 792,293 757,310 703,312 682,284 672,250 686,192")]
# the colours: the words, stems and flowers taken out first
m = Image.new('L',(W,H)); d = ImageDraw.Draw(m)
for L in (WORDS+'\n'+LIGHTLY+'\n'+STEMS).split('\n'): d.line(T(L),fill=255,width=17,joint='curve')
m = np.array(m)>0
fill = cv2.inpaint(cv2.resize(u8,(W//2,H//2),interpolation=cv2.INTER_AREA), cv2.resize(m.astype(np.uint8),(W//2,H//2),interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA)
u8 = np.where(m[...,None], cv2.resize(fill,(W,H)), u8)
small = cv2.resize(u8,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
lab = cv2.cvtColor(small, cv2.COLOR_RGB2LAB); lab[...,0] = np.minimum(lab[...,0],93)
ab = lab[...,1:]; ab -= np.median(ab[(lab[...,0]>84)&(np.abs(ab).sum(2)<8)],0)
C = cv2.GaussianBlur(np.hypot(ab[...,0],ab[...,1]),(0,0),.9); Ls = cv2.GaussianBlur(lab[...,0],(0,0),.9)
Y = np.arange(h)[:,None]/K*np.ones((1,w)); X = np.arange(w)[None]/K*np.ones((h,1))
paper = (C<5.0)&(Ls>74)
vz = Image.new('L',(W,H)); ImageDraw.Draw(vz).polygon(T("250,911 480,880 780,880 972,945 1010,1056 1060,1146 1125,1221 1200,1306 1250,1396 1285,1486 1300,1700 1200,1975 0,1975 0,1356 98,1216 165,1136 215,1036"),fill=255)
vz = np.array(vz.resize((w,h),0))>0
paper = np.where(vz,(C<2.6)&(Ls>70),paper)
paper |= (Y<190)&(X>560) | (Y<345)&(X>240)&(X<840) | (X>1425)&((Y<352)|(Y>1010)) | (Y<60)&(X>60) | (X>1462)
pn,pl,ps,_ = cv2.connectedComponentsWithStats((~paper).astype(np.uint8),connectivity=8)
for i in range(1,pn):
    if ps[i,4]<24: paper[pl==i]=True
ab *= 1.45; lab[...,2] += 5
Z = lab[~paper]; cv2.setRNGSeed(3)
_,k,c = cv2.kmeans(Z,40,None,(3,80,.1),5,cv2.KMEANS_PP_CENTERS)
lab[~paper] = c[k.ravel()]; lab[paper] = (94,1,7)
out = np.clip(cv2.cvtColor(lab.astype(np.float32),cv2.COLOR_LAB2RGB)*255,0,255).round().astype(np.uint8)
P = tuple(int(v) for v in out[paper][0])
sheet = Image.new('RGB',(w+M,h+M),P); sheet.paste(Image.fromarray(out),(0,M)); d = ImageDraw.Draw(sheet)
px = lambda pts,dx=0,dy=0: [(int(np.floor(x*K))+dx, int(np.floor(y*K))+M+dy) for x,y in pts]
def line(L,col,**k): d.line(px(T(L)),fill=col,**k)
for L in OUTLINE.split('\n'): line(L,(150,134,150))
for L in STEMS.split('\n'): line(L,(96,90,100))
for (cx,cy),dark,light,ends in FLOWERS:
    for e in T(ends): d.line(px([(cx,cy),e],0,1),fill=light)
    for e in T(ends): d.line(px([(cx,cy),e]),fill=dark)
line("365,188 474,280",(92,146,164)); 
for L in ("1430,22 1480,22","1430,30 1480,30","1430,40 1480,40","1430,50 1480,50","1430,72 1480,72","1430,80 1480,80","1430,90 1480,90","1430,100 1480,100"): line(L,(196,170,200))
for L in LIGHTLY.split('\n'): line(L,FAINT)
line("307,1655 316,1735",(238,214,176))
for L in WORDS.split('\n'): line(L,INK)
for L in ("1138,4 1165,45 1198,90","1191,2 1165,45 1138,90","1163,0 1166,90"): line(L,(98,56,110),width=2)
line("1387,137 1412,137",(96,90,100),width=2)
d.line((0,sheet.height-1,sheet.width-1,sheet.height-1,sheet.width-1,0),fill=(206,190,172)); sheet.save(ROOT / 'assets/source/guest-services/letter-vase.png'); print(sheet.size, len(sheet.getcolors()))
