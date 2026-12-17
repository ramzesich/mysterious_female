# The generated pieces cut out by the rough's own outlines and laid where the rough has them.
import os, sys, statistics as st
P=os.environ['LOCALAPPDATA']+'/Temp/bumbusik-npc/prom/'; sys.path.insert(0,P)
import layout1 as Y
from PIL import Image
D='assets/source/ship/promenade/'; F=P+'layers_full/'; X0,Y0=5280,1000
G={n:Image.open(D+n+'.png').convert('RGBA') for n in ('davit','rafts','oval-ladder','win-upper','win-lower')}
L={n:Image.open(F+n+'.png') for n in ('wall','davits','ladder')}
WALL=(0xc9,0xce,0xd3)
def wash(q,k=.12):
    p=q.load()
    for x in range(q.width):
        for y in range(q.height):
            c=p[x,y]
            if c[3]: p[x,y]=tuple(round(a+(b-a)*k) for a,b in zip(c[:3],WALL))+(c[3],)
    return q
def cut(g,gx,gy,layer,wx,wy,w,h):           # the piece g at (gx, gy), by the layer's own alpha at world (wx, wy)
    m=L[layer].crop((wx-X0,wy-Y0,wx-X0+w,wy-Y0+h)); q=G[g].crop((gx,gy,gx+w,gy+h)); mp,qp=m.load(),q.load()
    for x in range(w):
        for y in range(h):
            if mp[x,y][3]<200: qp[x,y]=(0,0,0,0)
    return q
leg=cut('davit',4,0,'davits',7415-28,1140,56,140)
head=cut('davit',72,0,'davits',7415-24,1006,48,46)
raft=cut('rafts',0,0,'davits',6842-10,1070,136,62)
oval=cut('oval-ladder',4,32,'wall',8093-28,1168,56,64)
hose=cut('davit',76,68,'wall',7030-8,1228,40,34)
vent=cut('davit',75,110,'wall',6840-4,1172,42,30)
lad=cut('oval-ladder',76,3,'ladder',10504-16,1090,32,122)
# --- the windows whole: 380 x 262 from (6396, 1018)
U,V=G['win-upper'].load(),G['win-lower'].load()
W=Image.new('RGBA',(380,262),(0,0,0,0)); w=W.load()
dark=lambda c: c[2]-c[0]>20 and c[0]<110
ug=[U[x,y] for x in range(150,185) for y in range(20,60)]; lg=[V[x,y] for x in range(178,200) for y in range(30,90)]
off=tuple(st.median(c[i] for c in lg)-st.median(c[i] for c in ug) for i in range(3)); print('glass offset',off)
for x in range(3,376):
    for y in range(128):
        if y<2: continue
        xx=x if x<251 else x-123
        if x>=372: xx=378-x
        c=U[min(251,xx),y]
        if dark(c): c=tuple(max(0,min(255,round(v+d))) for v,d in zip(c[:3],off))+(255,)
        w[x,y]=c
def plain(x): k=(x%52); return 178+(k if k<26 else 51-k)
for x in range(3,376):
    for y in range(132):
        if x<236: xx=x if x<200 or x>=235 else plain(x)
        elif x<241: xx=x-236+171                      # a mullion
        elif x<305: xx=plain(x)
        elif x<310: xx=x-305+171
        elif x<361: xx=plain(x)
        elif x<372: xx=x-361+160                      # the last pane's curtain
        else: xx=378-x
        w[x,128+y]=V[max(0,min(251,xx)),y]
W.save(D+'windows-joined.png')
win=wash(W.copy())
# --- laid out
wall=L['wall'].copy(); dav=L['davits'].copy()
def clear(im,x,y,ww,h): im.paste((0,0,0,0),(x-X0,y-Y0,x-X0+ww,y-Y0+h))
def put(im,q,x,y): im.alpha_composite(q,(x-X0,y-Y0))
clear(wall,6396,1018,380,260); put(wall,win,6396,1018)
for x in Y.OVALS: clear(wall,x-23,1171,47,59); put(wall,wash(oval.copy()),x-28,1168)
for x in (7987,8093,8558,9773,10123,10238):
    if not any(abs(x-v)<5 for v in Y.OVALS):          # the old round one under it, where the new one stands elsewhere
        for yy in range(1194,1222):
            for xx in range(x-13,x+14):
                if not wall.getpixel((xx-X0,yy-Y0))[3]: wall.putpixel((xx-X0,yy-Y0),WALL+(255,))
for x in Y.HOSES: clear(wall,x,1232,24,32); put(wall,wash(hose.copy()),x-8,1228)
for x in Y.VENTS: clear(wall,x,1176,34,22); put(wall,wash(vent.copy()),x-4,1172)
plain_leg=leg.crop((0,2,56,12))
for x in Y.HEADS:
    if x in (6098,6249): put(dav,wash(head.crop((0,0,48,15))),x-24,1006); continue
    clear(dav,x-24,1006,48,126)
    up=Image.new('RGBA',(48,126),(0,0,0,0))
    for yy in range(40,126): up.paste(head.crop((0,38,48,39)),(0,yy))
    up.paste(head.crop((0,0,48,40)),(0,0)); put(dav,wash(up),x-24,1006)
for x in Y.LEGS: clear(dav,x-28,1141,56,139); put(dav,wash(leg.copy()),x-28,1140)
for x in Y.RACKS: clear(dav,x-10,1070,136,62); put(dav,wash(raft.copy()),x-10,1070)
lay=Image.new('RGBA',L['ladder'].size,(0,0,0,0))
for x in Y.LADDERS: put(lay,lad,x-16,1090)
wall.save(F+'wall.png'); dav.save(F+'davits.png'); lay.save(F+'ladder.png')
for n,q in (('davit-leg',leg),('davit-head',head),('rafts',raft),('oval',oval),('hose-box',hose),('vent',vent),('ladder',lad)): q.save(D+n+'-cut.png')
