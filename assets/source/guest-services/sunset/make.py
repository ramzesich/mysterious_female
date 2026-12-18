"""Guest Services' third letter, a note written on an opened envelope (the user's photo of it, 2026-12-18), as the game's pixels:
`../letter-sunset.png`.

    python assets/source/guest-services/sunset/make.py

By rule from the photo (`reference/letters/sunset.jpg`, git-ignored, never committed or sent anywhere): the envelope by its outline, its
light evened out, the paper and its pale print brought to four tones, the leaf bands to 22 colours; the ink taken off the paper, shrunk
by itself and laid back in three strengths. Only the heart under the exclamation mark is drawn again. Seen closer than the whole envelope
(the user's choice, B): the flap's tip and the foot are outside it.
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
im = cv2.imread(str(ROOT / 'reference/letters/sunset.jpg'))[...,::-1].astype(np.float32).copy(order='C')/255
H,W = im.shape[:2]
T = lambda s: [tuple(map(float,p.split(','))) for p in s.split()]
SHAPE = T("0,940 60,891 100,853 300,687 405,595 520,501 600,424 660,374 700,355 745,345 780,342 820,346 860,358 905,383 945,409 1050,494 1200,616 1350,732 1500,849 1500,1594 1440,1641 1356,1715 304,1715 200,1621 100,1531 0,1436")
mk = Image.new('L',(W,H)); ImageDraw.Draw(mk).polygon(SHAPE,fill=255); mk = np.array(mk)>0
g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
# the ink, against the paper round it
bg = cv2.medianBlur((cv2.resize(g,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)*255).astype(np.uint8),31).astype(np.float32)/255
rel = g/cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC)
zone = np.zeros((H,W),bool); zone[625:865,405:1065]=True; zone[1185:1425,85:1385]=True
m = (rel<.70)&zone
n,l,s,_ = cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
m = np.array([i>0 and s[i,4]>=22 for i in range(n)])[l]
ink = np.clip((.86-rel)/.45,0,1)*cv2.dilate(m.astype(np.uint8),np.ones((7,7)))
# its light: what the bare paper has, smoothly
yy,xx = np.mgrid[0:H,0:W]; X = xx/W*2-1; Y = yy/H*2-1
P = lambda x,y: np.stack([x**i*y**j for i in range(5) for j in range(5-i)],-1)
bare = cv2.erode(mk.astype(np.uint8),np.ones((15,15)))>0
bare &= (ink<.02)&~((yy>925)&(yy<1125))&(g>.35)
idx = np.argwhere(bare); idx = idx[np.random.default_rng(1).choice(len(idx),60000)]
A = P(X[idx[:,0],idx[:,1]],Y[idx[:,0],idx[:,1]])
def fit(t):
    b=t[idx[:,0],idx[:,1]]; w=np.ones(len(b))
    for _ in range(10):
        c=np.linalg.lstsq(A*w[:,None],b*w,rcond=None)[0]; r=b-A@c; w=np.where(r<-.02,.2,1)/(1+np.abs(r)/.03)
    return P(X,Y)@c
light = np.stack([np.clip(fit(cv2.GaussianBlur(im[...,k],(0,0),4)),.2,1) for k in range(3)],-1)
f = np.clip(im/light,0,1.06).astype(np.float32)
fill = cv2.inpaint((np.clip(f*.94,0,1)*255).astype(np.uint8)[::2,::2].copy(), (cv2.dilate(m.astype(np.uint8),np.ones((9,9)))[::2,::2]).copy(), 5, cv2.INPAINT_TELEA)
f = np.where(cv2.dilate(m.astype(np.uint8),np.ones((9,9)))[...,None]>0, cv2.resize(fill,(W,H)).astype(np.float32)/255, f*.94)
HEART = ('.XX.XX.','X..X..X','X.....X','.X...X.','..X.X..','...X...')
hb = np.zeros((H,W),bool); hb[1334:1372,1312:1352]=True        # (the heart under the exclamation mark: drawn again, as an outline, at any size)
ink[hb] = 0
def build(K, box):
    x0,y0,x1,y1 = box; w,h = round((x1-x0)*K),round((y1-y0)*K)
    R = lambda a: cv2.resize(a[y0:y1,x0:x1].astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    a = R(mk)>.5; mm = R(mk)
    c = R(f*mk[...,None])/np.maximum(mm,1e-3)[...,None]
    lab = cv2.cvtColor(np.clip(c,0,1).astype(np.float32),cv2.COLOR_RGB2LAB)
    Yc = (np.arange(h)[:,None]/K+y0)*np.ones((1,w))
    C = np.hypot(lab[...,1],lab[...,2])
    pap = a&((Yc<930)|(Yc>1118)|(C<7)&(lab[...,0]>80))&~((C>9)&(lab[...,1]>7))
    # the paper: a warm white and the print's few soft tones, smoothed of its grain
    L = cv2.bilateralFilter(lab[...,0].astype(np.float32),5,6,2)
    L = np.where(Yc<930,96,L)
    tones = [(94,1.2,8),(89.5,1.2,7.5),(84.5,1.2,7),(79.5,1.4,7)]
    t = np.select([L>88.5,L>84,L>79],[0,1,2],3)
    for i,v in enumerate(tones): lab[pap&(t==i)] = v
    lf = a&~pap; ab = lab[...,1:]; ab[lf] *= 1.25
    cv2.setRNGSeed(3); _,k,cc = cv2.kmeans(lab[lf].astype(np.float32),22,None,(3,80,.1),5,cv2.KMEANS_PP_CENTERS); lab[lf]=cc[k.ravel()]
    out = np.clip(cv2.cvtColor(lab.astype(np.float32),cv2.COLOR_LAB2RGB)*255,0,255)
    q = R(ink)
    for lo,hi,al in ((.13,.25,.28),(.25,.42,.62),(.42,9,1)):
        z=(q>lo)&(q<=hi)&a; out[z]=out[z]*(1-al)+np.array([34,32,38])*al
    hx,hy = round((1332-x0)*K)-3, round((1353-y0)*K)-3
    for j,r in enumerate(HEART):
        for i_,v in enumerate(r):
            if v=='X': out[hy+j,hx+i_] = (34,32,38)
    # the sheet's edge
    e = a&~(cv2.erode(np.pad(a,1).astype(np.uint8),np.ones((3,3)))[1:-1,1:-1]>0)
    out[e] = out[e]*.82
    rgba = np.dstack([out.round().astype(np.uint8),(a*255).astype(np.uint8)])
    i = Image.fromarray(rgba); i.save(ROOT / 'assets/source/guest-services/letter-sunset.png'); print(i.size)
build(.275, (0, 590, 1500, 1540))
