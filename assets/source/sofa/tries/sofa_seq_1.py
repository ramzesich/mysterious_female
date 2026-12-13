import sys,os,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
t=sys.argv[1]; C='assets/source/things/tries/sofa/clips'; O='assets/source/things/tries/sofa/cut'; os.makedirs(O,exist_ok=True)
def pal(*ns):
    s=set()
    for n in ns:
        a=np.array(Image.open(n).convert('RGBA')); s|={tuple(int(v) for v in p[:3]) for p in a[a[...,3]>0]}
    return np.array(sorted(s))
YP=pal(t+'/cut-young-done.png'); OP=pal(t+'/old-armless.png',t+'/old-scratch.png')
YP=np.array([p for p in YP if not(p[1]>p[0]+12 and p[1]>p[2]+12)]); OP=np.array([p for p in OP if not(p[1]>p[0]+12 and p[1]>p[2]+12)])
def cut(clip,i,P):
    a=np.array(Image.open(f'{C}/{clip}/{i:02d}.png')).astype(int); g=(a[...,1]>a[...,0]+45)&(a[...,1]>a[...,2]+45); m=~g; l,n=N.label(m,np.ones((3,3))); m=l==1+np.argmax(N.sum(m,l,range(1,n+1)))
    q=P[np.argmin(((a[:,:,None]-P[None,None])**2).sum(-1),-1)]; o=np.zeros((96,96,4),np.uint8); o[...,:3]=q; o[...,3]=m*255; o[~m]=0; return Image.fromarray(o)
F={}
for n,c,fr,P in(('heave','yheave1',range(0,8),YP),('wipe','ywipe8',range(0,17),YP),('raise','oraise1',(0,3,4,5,6,7,8),OP),('scratch','oscratch1',range(0,8),OP),('point','opoint5',range(0,17),OP)):
    F[n]=[cut(c,i,P) for i in fr]
    if n=='wipe':          # (his hanging hand: black px past its outline, the user, 2026-12-13)
        for k,xy in ((10,[(18,61)]),(11,[(20,62)]),(12,[(19,62),(19,63),(20,62)])):
            for q in xy: F[n][k].putpixel(q,(0,0,0,0))
        F[n][13].putpixel((23,64),(6,5,10,255))
    for k,i in enumerate(F[n]): i.save(f'{O}/{n}-{k:02d}.png')
sofa=Image.open(t+'/sofa-tilt-16.png')
# where each canvas stands in the 160 x 136 window: the young one's at his still's place, the old one's by his feet
YX,YY=2+8-22,52+2-30; ok=Image.open(t+'/old-armless.png'); OX,OY=92-36,(10-6+2)-42
ROCK={2:(1,-1),3:(2,-2),4:(2,-2),5:(1,-1)}
EDGE=np.array([180,189,199,208,218,228,238,247,257,268,277,287,296,306,316]); ARM=36; MS=100; seq=[]
def young(ms):
    if ms<2700: return 'heave',int(ms//112.5)%8
    if ms<4020: return 'wipe',int((ms-2700)//110)
    if ms<5600: return 'wipe',12
    if ms<6040: return 'wipe',13+int((ms-5600)//110)
    return 'heave',0
def old(ms):
    if ms<900: return 'raise',0
    if ms<1500: return 'raise',1+min(5,int((ms-900)//100))
    if ms<3120: return 'scratch',int((ms-1500)//135)%8
    if ms<3720: return 'raise',6-min(5,int((ms-3120)//100))
    if ms<4100: return 'raise',0
    if ms<4100+17*105: return 'point',int((ms-4100)//105)
    return 'raise',0
TOTAL=6300
for ms in range(0,TOTAL,MS):
    yc,yk=young(ms); oc,ok_=old(ms); dx,dy=ROCK.get(yk,(0,0)) if yc=='heave' and ms<2700 else (0,0)
    g=Image.new('RGBA',(160,136))
    def put(i,x,y): g.alpha_composite(i.crop((max(0,-x),max(0,-y),96,96)) if i.size==(96,96) else i,(max(0,x),max(0,y)))
    # (His feet behind the sofa's end; only the hand he points with over its arm. The young one behind the steps above the
    # ones he stands on: the user, 2026-12-13.)
    put(F[oc][ok_],OX,OY); put(sofa,38+dx,25+dy)
    if oc=='point':
        arm=np.array(F[oc][ok_]); yy,xx=np.mgrid[0:96,0:96]; arm[(yy+OY>=ARM)|(xx+OX>=97)]=0; put(Image.fromarray(arm),OX,OY)
    yf=np.array(F[yc][yk]); yy,xx=np.mgrid[0:96,0:96]; n=np.searchsorted(EDGE,xx+YX+176,side='right')-1; yf[(n>=2)&(yy+YY+36>=156-8*n)]=0; put(Image.fromarray(yf),YX,YY); seq.append(g)
W=8; S=Image.new('RGBA',(160*W,136*((len(seq)+W-1)//W)))
for k,g in enumerate(seq): S.paste(g,(k%W*160,k//W*136))
S.save(t+'/sofa-seq.png'); json.dump(dict(n=len(seq),w=W,ms=MS),open(t+'/sofa-seq.json','w')); print(len(seq),S.size)
