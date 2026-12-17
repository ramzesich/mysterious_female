# The rough of the six pieces (no game file is written): layers drawn flat by rule, world px from (X0, Y0).
import os, sys
sys.path.insert(0,os.environ['LOCALAPPDATA']+'/Temp/bumbusik-npc/prom')
import layout1 as Y
from pathlib import Path
from PIL import Image, ImageDraw
O=Path(os.environ['LOCALAPPDATA'])/'Temp/bumbusik-npc/prom'/'layers_full'; O.mkdir(exist_ok=True)
X0,X1,Y0=5280,11568,1000; W,H=X1-X0,292
def h(c,a=255): return tuple(int(c[i:i+2],16) for i in (1,3,5))+(a,)
LIT,WHT,S1,S2,S3,S4,INK=map(h,('#ffffff','#eff1f2','#dbe0e4','#bcc5cd','#97a2ae','#6d7886','#454e5e'))
WALL=h('#c9ced3')
class L:
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0)); s.d=ImageDraw.Draw(s.im)
    def r(s,x,y,w,hh,c):
        if w>0 and hh>0: s.d.rectangle((x-X0,y-Y0,x-X0+w-1,y-Y0+hh-1),fill=c)
    def a(s,x,y,w,hh,c):      # blended
        t=Image.new('RGBA',s.im.size,(0,0,0,0)); t.paste(c,(x-X0,y-Y0,x-X0+w,y-Y0+hh)); s.im=Image.alpha_composite(s.im,t); s.d=ImageDraw.Draw(s.im)
    def save(s,n): s.im.save(O/f'{n}.png')
mix=lambda a,b,k: tuple(round(p+(q-p)*k) for p,q in zip(a[:3],b[:3]))+(255,)
G0,G1=h('#222a4a'),h('#39466f')
def glass(l,x,y,w,hh,top,bot,curtain=''):
    for i in range(hh):
        k=(y+i-top)/(bot-top); l.r(x,y+i,w,1,mix(G0,G1,round(k*5)/5))
    cu=[h('#59658a'),h('#6f7b9c'),h('#4b5679')]
    for side in curtain:
        n=9
        for j in range(n):
            cx=x+j if side=='l' else x+w-1-j
            l.r(cx,y,1,hh,cu[(j//2)%3])
    l.r(x,y,w,1,h('#161b33')); l.r(x,y,1,hh,h('#1b2140'))
def sheen(l,x0,x1,y0,y1,starts):   # one slant of light over the whole front, only on glass
    px=l.im.load()
    for y in range(y0,y1):
        for s,wd in starts:
            xs=s-(y-y0)//2
            for x in range(xs,xs+wd):
                if x0<=x<x1:
                    p=px[x-X0,y-Y0]
                    if p[3] and p[2]-p[0]>25 and p[0]<130: px[x-X0,y-Y0]=mix(p,h('#9db4d8'),0.16)
# --- 5 and 6: the windows, the wall
w=L()
a,b=6399,6772
w.r(a,1020,b-a,258,S2); w.r(a,1020,b-a,1,S4); w.r(a,1020,1,258,S3); w.r(b-1,1020,1,258,S4); w.r(a+1,1021,b-a-2,1,WHT)
n=6; pw=(b-a-8-(n-1)*5)/n
for i in range(n):
    x=round(a+4+i*(pw+5)); ww=round(a+4+i*(pw+5)+pw)-x
    w.r(x-1,1025,ww+2,104,S4); glass(w,x,1026,ww,74,1026,1130,'l' if i%2==0 else 'r'); w.r(x,1100,ww,3,S1); w.r(x,1102,ww,1,S3)
    glass(w,x,1103,ww,26,1026,1130)
    w.r(x+ww+1,1025,1,104,LIT)
w.r(a,1129,b-a,20,S2)
# below: fixed panes, the ladder's steel panel, then glass doors between fixed panes
def pane(x,ww,cur=''):
    w.r(x-1,1149,ww+2,127,S4); glass(w,x,1150,ww,14,1150,1276); w.r(x,1164,ww,3,S1); w.r(x,1166,ww,1,S3)
    glass(w,x,1167,ww,97,1150,1276,cur); w.r(x,1264,ww,12,S1); w.r(x,1264,ww,1,LIT); w.r(x,1275,ww,1,S3)
def door(x,ww,hand):
    w.r(x-1,1149,ww+2,127,S4); glass(w,x,1150,ww,14,1150,1276); w.r(x,1164,ww,3,S1); w.r(x,1166,ww,1,S4)
    w.r(x,1167,ww,109,S1); w.r(x,1167,1,109,LIT); w.r(x+ww-1,1167,1,109,S3)
    glass(w,x+4,1171,ww-8,86,1150,1276); w.r(x+4,1257,ww-8,1,S3)
    hx=x+ww-7 if hand=='r' else x+5
    w.r(hx,1212,2,18,S1); w.r(hx+1,1213,1,16,S3)
pane(6403,64,'l')
w.r(6470,1146,44,132,S1); w.r(6470,1146,1,132,LIT); w.r(6513,1146,1,132,S3)
for yy in (1152,1268):
    for xx in (6474,6508): w.r(xx,yy,2,2,S3)
pane(6517,50,'r'); pane(6571,61,''); pane(6636,65,''); pane(6705,63,'r')
sheen(w,a,b,1025,1129,[(6470,14),(6492,5),(6700,20),(6730,6)]); sheen(w,a,b,1149,1276,[(6470,12),(6660,18),(6688,5),(6790,10)])
w.r(a,1276,b-a,1,S4)
# the ovals (the old round ones painted over with the wall first)
from math import hypot
for cx in (7987,8093,8558,9773,10123,10238,5544): w.r(cx-13,1194,27,28,WALL)
for cx in Y.OVALS:
    cy=1200
    for y in range(cy-29,cy+30):
        for x in range(cx-23,cx+24):
            f=lambda rx,ry: hypot((x-cx)/rx,(y-cy)/ry)
            if f(21.5,27.5)<=1:
                t=(x-cx)/21+(y-cy)/27
                c=S1 if t<-0.5 else (S2 if t<0.45 else S3)
                if f(20.5,26.5)>1: c=S4
                if f(17.5,23.5)<=1: c=S4
                if f(16.5,22.5)<=1:
                    k=(y-cy+22)/44; c=mix(G0,G1,round(k*4)/4)
                    if -20<(x-cx)*1.0+(y-cy)*0.5+10<-12 or -9<(x-cx)+(y-cy)*0.5+10<-7: c=mix(c,h('#9db4d8'),0.25)
                w.r(x,y,1,1,c)
    for dx,dy in ((0,-25),(0,25),(-19,0),(19,0),(-14,-18),(14,-18),(-14,18),(14,18)): w.r(cx+dx,cy+dy,1,1,S4)
# the wall's quiet things: a pipe run under the walkway, hose boxes, a vent
for aa,bb in ((6048,6395),(6776,10656)):
    for yy,c in ((1152,S1),(1153,S2),(1154,S3)): w.r(aa,yy,bb-aa,1,c)
for xx in Y.CLIPS: w.r(xx-1,1150,3,7,S3); w.r(xx-1,1150,1,7,S1)
def hose(x,y):
    R,RL,RD=h('#c8585c'),h('#dc7a78'),h('#963f4c')
    w.r(x,y,24,30,RD); w.r(x+1,y+1,22,28,R); w.r(x+1,y+1,22,1,RL); w.r(x+1,y+1,1,28,RL)
    w.r(x+4,y+5,16,14,h('#5d4350')); 
    for i in range(3): w.r(x+6+i,y+7+i*3,12-2*i,2,h('#e0d8cc'))
    w.r(x+5,y+22,14,4,WHT); w.r(x+20,y+14,2,4,S1); w.a(x,y+30,24,2,(0,0,0,30))
for x in Y.HOSES: hose(x,1232)
def vent(x,y):
    w.r(x,y,34,22,S3); w.r(x+1,y+1,32,20,S2)
    for i in range(4): w.r(x+3,y+3+i*4,28,2,S4); w.r(x+3,y+5+i*4,28,1,S1)
for x in Y.VENTS: vent(x,1176)
w.save('wall')
# --- 1: the davits (behind her) and the station signs
d=L()
def davit(x):
    # plinth on the promenade
    d.r(x-17,1247,34,33,S1); d.r(x-17,1247,34,2,LIT); d.r(x+11,1249,6,31,S2); d.r(x+16,1249,1,31,S3); d.r(x-17,1249,1,31,WHT); d.r(x-19,1276,38,4,S2); d.r(x-19,1276,38,1,WHT)
    d.a(x+17,1250,5,30,(40,50,70,28))
    for y in range(1010,1247):            # the leg, flaring to its foot, its right side in shade
        k=(y-1010)/237; hw=round(6+3*k+ (6*max(0,(y-1212)/35)**1.6 if y>1212 else 0))
        d.r(x-hw,y,2*hw,1,WHT); d.r(x-hw,y,1,1,S3); d.r(x-hw+1,y,1,1,LIT); d.r(x+hw-4,y,3,1,S2); d.r(x+hw-1,y,1,1,S4)
    for y in (1160,1180,1200):            # its lightening holes
        d.d.ellipse((x-4-X0,y-Y0,x+2-X0,y+8-Y0),fill=S3); d.d.ellipse((x-3-X0,y+1-Y0,x+2-X0,y+8-Y0),fill=S2)
    d.r(x-13,1238,26,3,S2); d.r(x-13,1238,26,1,LIT)
    d.r(x-11,1243,3,3,h('#c8585c')); d.r(x+8,1243,3,3,h('#c8585c'))
def head(x):
    d.r(x-16,1008,32,9,WHT); d.r(x-16,1016,32,1,S3); d.r(x-16,1008,1,8,S3); d.r(x+15,1008,1,8,S4); d.r(x-15,1008,30,1,LIT)
    d.d.ellipse((x-5-X0,1010-Y0,x+5-X0,1020-Y0),fill=S3,outline=S4); d.d.ellipse((x-2-X0,1013-Y0,x+2-X0,1017-Y0),fill=WHT,outline=S4)
davs=Y.LEGS
for x in Y.LEGS: davit(x)
for x in Y.HEADS:
    if x not in Y.LEGS and x not in [6048+50,6048+201]:      # (over the walled ends: the leg stands on the wall's top)
        for y in range(1010,1131): d.r(x-6,y,12,1,WHT); d.r(x-6,y,1,1,S3); d.r(x-5,y,1,1,LIT); d.r(x+2,y,3,1,S2); d.r(x+5,y,1,1,S4)
    head(x)
def station(x,letter):
    g,gl=h('#3f8f6d'),h('#6fb593')
    for xx in (x-10,x+9): d.r(xx,1142,1,12,S4)
    d.r(x-16,1154,32,22,S4); d.r(x-15,1155,30,20,g); d.r(x-15,1155,30,1,gl)
    d.r(x-12,1158,13,14,WHT)
    for p in ((-9,1161),(-4,1161),(-9,1167),(-4,1167)): d.r(x+p[0],p[1],2,2,g)
    d.r(x-7,1164,3,2,g)
    G={'B':('110','101','110','101','110'),'C':('011','100','100','100','011'),'D':('110','101','101','101','110'),'E':('111','100','110','100','111')}[letter]
    for j,row in enumerate(G):
        for i,c in enumerate(row):
            if c=='1': d.r(x+5+i*2,1160+j*2,2,2,WHT)
def raft(x,y):      # a life raft in its canister: two shells, a seam, two straps, lying on its cradle
    for j in range(22):
        e=3 if j in(0,21) else 2 if j in(1,20) else 1 if j in (2,19) else 0
        d.r(x+e,y+j,54-2*e,1,LIT if j<3 else WHT if j<9 else S1 if j<14 else S2 if j<18 else S3)
    d.r(x+1,y+10,52,1,S4); d.r(x+1,y+11,52,1,LIT)
    for q in (13,38): d.r(x+q,y,3,22,S3); d.r(x+q,y,1,22,S1)
    d.r(x+22,y+14,10,4,h('#c8585c'))
    d.r(x,y+3,1,16,S4); d.r(x+53,y+3,1,16,S4); d.r(x+3,y+21,48,1,S4); d.r(x+3,y,48,1,S3)
def rack(x):
    for i in (0,1):
        bx=x+i*62
        raft(bx,1104); raft(bx,1077)
        for yy in (1099,1126): d.r(bx+6,yy,8,5,S3); d.r(bx+40,yy,8,5,S3); d.r(bx+6,yy,8,1,S1); d.r(bx+40,yy,8,1,S1)
    for xx in (x-6,x+56,x+118): d.r(xx,1074,4,58,S1); d.r(xx,1074,1,58,LIT); d.r(xx+3,1074,1,58,S4)
    for yy in (1099,1126): d.r(x-6,yy+3,128,2,S2); d.r(x-6,yy+4,128,1,S4)
for x in Y.RACKS: rack(x)
for x,l in Y.STATIONS: station(x,l)
d.save('davits')
# --- the cables, over the davits and behind the boats
c=L()
EYE={'lifeboat':(1034,1039),'tender':(1023,1023),'rescue':(1029,1029)}
for bx,kk in Y.BOATS:
    for hx,e in zip(Y.HOOK[kk],EYE[kk]):
        for y in range(1019,e): c.r(bx+hx-1,y,3,1,h('#1a1f23')); c.r(bx+hx,y,1,1,h('#6b6b68') if (y//2)%2 else h('#41464b'))
c.save('cables')
# --- 1 and 3: the walkway's edge and its crew railing
k=L()
for x in range(X0,X1):
    for y,cc in ((1130,LIT),(1131,WHT),(1132,WHT),(1133,WHT),(1134,S1),(1135,S2),(1136,S4),(1137,S1),(1138,S1),(1139,S2),(1140,S4)): k.r(x,y,1,1,cc)
k.a(X0,1141,W,4,(50,60,80,46)); k.a(X0,1145,W,3,(50,60,80,22))
for x in Y.WPOSTS:
    k.r(x-1,1106,3,25,WHT); k.r(x+1,1108,1,22,S3); k.r(x-3,1128,7,2,WHT); k.r(x-3,1129,7,1,S3); k.r(x,1133,1,1,S3)
for x in Y.BRACKETS:
    for i in range(12): k.r(x-5+i//3,1141+i,10-2*(i//3),1,S1); k.r(x+4-i//3,1141+i,1,1,S3); k.r(x-5+i//3,1141+i,1,1,LIT)
    k.r(x-2,1153,4,1,S4)
k.r(X0,1105,W,1,LIT); k.r(X0,1106,W,1,WHT); k.r(X0,1107,W,1,S3)
k.r(X0,1118,W,1,LIT); k.r(X0,1119,W,1,S3)
k.save('walkrail')
# --- the columns
COLS=[x for x in Y.COLUMNS if 6048<x<10656]
q=L()
for x in COLS:
    for i,cc in enumerate((S3,WHT,LIT,LIT,WHT,WHT,S1,S1,S2,S4)): q.r(x-5+i,1008,1,272,cc)
    for yy,ww in ((1008,18),(1274,18)): q.r(x-ww//2,yy,ww,5,WHT); q.r(x-ww//2,yy+4,ww,1,S3); q.r(x-ww//2,yy,ww,1,LIT)
    for yy in (1141,): q.r(x-7,yy-12,14,13,WHT); q.r(x+5,yy-12,2,13,S2); q.r(x-7,yy,14,1,S4); q.r(x-7,yy-12,14,1,LIT)
    for dx in (-5,4):
        for yy in (1133,1137): q.r(x+dx,yy,1,1,S4)
q.save('columns')
COLS=[x for x in Y.COLUMNS if not 6048<x<10656]
q=L()
for x in COLS:
    for i,cc in enumerate((S3,WHT,LIT,LIT,WHT,WHT,S1,S1,S2,S4)): q.r(x-5+i,1008,1,272,cc)
    for yy,ww in ((1008,18),(1274,18)): q.r(x-ww//2,yy,ww,5,WHT); q.r(x-ww//2,yy+4,ww,1,S3); q.r(x-ww//2,yy,ww,1,LIT)
    for yy in (1141,): q.r(x-7,yy-12,14,13,WHT); q.r(x+5,yy-12,2,13,S2); q.r(x-7,yy,14,1,S4); q.r(x-7,yy-12,14,1,LIT)
    for dx in (-5,4):
        for yy in (1133,1137): q.r(x+dx,yy,1,1,S4)
q.save('colbehind')
# --- 3: the promenade's railing
p=L()
for x in Y.PPOSTS:
    p.r(x-1,1252,3,28,WHT); p.r(x+1,1252,1,27,S3); p.r(x-1,1252,3,1,S3); p.r(x-3,1277,7,4,WHT); p.r(x-3,1277,7,1,LIT); p.r(x+2,1278,2,3,S3)
for y in (1257,1264,1271): p.r(6048,y,10656-6048,1,LIT); p.r(6048,y+1,10656-6048,1,S3)
for y,cc in ((1247,h('#c98a63')),(1248,h('#a35a40')),(1249,h('#8a4636')),(1250,h('#6a322e')),(1251,h('#4a2630'))): p.r(6048,y,10656-6048,1,cc)
for x in range(6140,10640,288): p.r(x,1247,1,4,h('#6a322e'))
# the walled ends, as the game has them
for a1,b1 in ((5280,6048),(10656,11568)):
    n1=(b1-a1-24)//104; pier=(b1-a1-n1*80)/(n1+1); ww=h('#e8eaec')
    p.r(a1,1152,b1-a1,28,ww); p.r(a1,1250,b1-a1,31,ww)
    for i in range(n1+1): p.r(round(a1+i*(80+pier)),1180,round(pier),70,ww)
    for i in range(n1): xx=round(a1+pier+i*(80+pier)); p.r(xx,1180,80,2,h('#c7dcd0')); p.r(xx,1250,80,2,h('#c7dcd0'))
p.save('promrail')
# --- 4: the ladder at 125 m, folded up as it is at first
t=L()
for lx in Y.LADDERS:
    
    def rails(x0,x1,ya,yb,cc=(h('#cfd6dc'),h('#8f9aa6'),h('#566070'))):
        for base in (lx-8,lx+6):
            for i in range(3): t.r(base+i,ya,1,yb-ya,cc[i])
    def rungs(ys):
        for y in ys: t.r(lx-5,y,11,1,h('#dfe4e8')); t.r(lx-5,y+1,11,1,h('#7b8693')); t.r(lx-5,y+2,11,1,h('#566070'))
    for y in (1162,1194): t.r(lx-12,y,24,4,h('#8f9aa6')); t.r(lx-12,y,24,1,h('#cfd6dc')); t.r(lx-11,y+1,1,1,INK); t.r(lx+10,y+1,1,1,INK)
    rails(0,0,1096,1208); rungs(range(1140,1204,8))
    for base in (lx-8,lx+6): t.r(base,1093,3,12,h('#e0b04a')); t.r(base,1093,1,12,h('#f3d27c')); t.r(base+2,1094,1,11,h('#9a7434')); t.r(base+(2 if base<lx else -2),1091,3,2,h('#e0b04a')); t.r(base+(2 if base<lx else -2),1091,3,1,h('#f3d27c'))    # the hoops turned in over the walkway
    t.r(lx-9,1206,19,3,h('#e0b04a')); t.r(lx-9,1206,19,1,h('#f3d27c')); t.r(lx-9,1208,19,1,h('#9a7434'))
t.save('ladder')
# --- 2: the lifeboats: the same outline, shaded by rule
DIG={'5':('111','100','110','001','110'),'7':('111','001','010','010','010')}
def boat(name,num):
    src=Image.open(f'assets/source/ship/lifeboats/{name}.png').convert('RGBA'); px=src.load(); bw,bh=src.size
    RUB=next(y for y in range(40,bh) if px[200,y][:3]==h('#3e3546')[:3]); 
    out=Image.new('RGBA',src.size,(0,0,0,0)); o=out.load()
    red=[h(c) for c in ('#f59a78','#ee6f58','#dd4d45','#c43c40','#a3303c','#7e2638')]
    hull=[h(c) for c in ('#ffffff','#f3f5f6','#e2e7ea','#c9d2d9','#a6b3bf','#7f8d9d')]
    kind=lambda c: 'red' if c in (h('#e83b3b')[:3],h('#ea4f36')[:3],h('#ae2334')[:3]) else 'hull' if c in (h('#ffffff')[:3],h('#c7dcd0')[:3],h('#9babb2')[:3]) else 'glass' if c in (h('#323353')[:3],h('#4d65b4')[:3]) else 'other'
    tops=[next((y for y in range(bh) if px[x,y][3] and kind(px[x,y][:3])=='red'),None) for x in range(bw)]
    bots=[next((y for y in range(bh-1,0,-1) if px[x,y][3] and y>RUB),None) for x in range(bw)]
    for x in range(bw):
        for y in range(bh):
            c=px[x,y]
            if not c[3]: continue
            t=kind(c[:3])
            if y<RUB-1 and (t in('red',) or (t=='glass' and False)):
                k=(y-tops[x])/max(1,(RUB-1-tops[x])); i=0 if y-tops[x]<2 else 1 if k<.16 else 2 if k<.52 else 3 if k<.8 else 4
                if c[:3]==h('#ae2334')[:3] and y<RUB-6: i=5          # (its drawn outlines, the hatch's and the windows')
                if x<24: i=min(5,i+(1 if x<14 else 0))
                if x>bw-30: i=min(5,i+1)
                o[x,y]=red[i]
            elif y>RUB+3 and t=='hull' and bots[x]:
                k=(y-RUB)/max(1,(bots[x]-RUB)); i=1 if k<.12 else 0 if k<.38 else 1 if k<.52 else 2 if k<.66 else 3 if k<.8 else 4 if k<.92 else 5
                if x>bw-26 or x<12: i=min(5,i+1)
                o[x,y]=hull[i]
            else: o[x,y]=c if t!='glass' else h('#27304f')
    D=ImageDraw.Draw(out)
    # the canopy's seams, with their lit edge; a reflective strip by the rub rail
    for x in (58,130,202,238,310,346):
        ty=tops[x]
        for y in range(ty+1,RUB-2):
            if kind(px[x,y][:3])=='red' and px[x,y][:3]!=h('#ae2334')[:3]: o[x,y]=red[4]; 
            if kind(px[x+1,y][:3])=='red' and px[x+1,y][:3]!=h('#ae2334')[:3]: o[x+1,y]=red[1]
    for x in range(24,bw-24):
        if (x//10)%3: 
            for y in (RUB-5,RUB-4):
                if kind(px[x,y][:3])=='red': o[x,y]=h('#f3d7c4') if y==RUB-5 else h('#d8a892')
    # the rub rail: rubber with a lit top
    for x in range(10,bw-10):
        if px[x,RUB][:3]==h('#3e3546')[:3]: o[x,RUB]=h('#6b6474')
    # the grab line, in loops from the rub rail
    for x in range(20,bw-20):
        u=(x-20)%28; y=RUB+5+round(5*(1-((u-14)/14)**2))
        o[x,y]=h('#d06a4a'); 
        if o[x,y+1][3]: o[x,y+1]=h('#b8c2ca')
        if u==0: D.rectangle((x-1,RUB+3,x,RUB+6),fill=h('#59636f'))
    # its number at the bow, a hull's seam
    for j,row in enumerate(DIG[num]):
        for i,cc in enumerate(row):
            if cc=='1': D.rectangle((46+i*3,RUB+16+j*3,48+i*3,RUB+18+j*3),fill=h('#39466f'))
    for x in range(22,bw-22):
        if o[x,RUB+14][:3] in [t[:3] for t in hull] and not 44<x<57: o[x,RUB+14]=hull[2]
    # the propeller in its guard, under the stern
    X=bw-28; Yb=bh-9
    D.line((X-12,Yb-6,X,Yb-6),fill=h('#59636f'),width=2)
    D.ellipse((X-3,Yb-14,X+3,Yb-6),fill=h('#9a7a4a'),outline=h('#54402e')); D.ellipse((X-3,Yb-5,X+3,Yb+3),fill=h('#9a7a4a'),outline=h('#54402e')); D.rectangle((X-2,Yb-7,X+3,Yb-4),fill=h('#c9a566'))
    D.rectangle((X+7,Yb-16,X+10,Yb+3),fill=h('#7f8d9d'),outline=h('#454e5e'))
    # washed 12% toward the ship's white, against its 25% today
    o=out.load(); PL=(0xE8,0xEA,0xEC)
    for x in range(bw):
        for y in range(bh):
            c=o[x,y]
            if c[3]: o[x,y]=tuple(round(a+(b-a)*.12) for a,b in zip(c[:3],PL))+(255,)
    out.save(O/f'boat_{name}.png')

