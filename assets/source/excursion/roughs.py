import math,random,os,re
from PIL import Image,ImageDraw,ImageFont
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R='C:/Users/ramze/Development/mysterious_female-refine/'
W,H=1920,128
now=Image.open('now.png').convert('RGBA').crop((96,32,96+W,170))
fore=Image.open('fore.png').convert('RGBA').crop((0,18,W,156)); q=np.array(fore); q[:,1036:1070]=0; q[20:50,1395:1520]=0
m=(q[...,0]>110)&(q[...,2]>110)&(q[...,1]<60)&(q[...,3]>0); q[m]=(90,84,96,255); 
g=q[20:52,708:748]; k=(abs(g[...,:3].astype(int)-np.array((90,84,96))).sum(2)<3)|((g[...,0]>60)&(g[...,2]>60)&(g[...,1]<g[...,0]*.8)&(g[...,1]<g[...,2]*.8)); g[k]=0
fore=Image.fromarray(q)
her=Image.open(R+'assets/sprites/her.png').convert('RGBA').crop((0,0,84,84))
A=R+'assets/ship/atrium/'; col=Image.open(A+'column.png').convert('RGBA'); ctr=Image.open(A+'counter.png').convert('RGBA'); w5=Image.open(A+'wall-5.png').convert('RGBA')
GL=dict(re.findall(r"(?:^|[ ,{])'?([A-Z0-9&])'?: '([.#|]+)'",open(R+'src/signs.js',encoding='utf8').read().split('const CAP')[0],re.M)); GL[' ']='..|..|..|..|..'
def word(d,x,y,t,c,s=1):
    for ch in t:
        g=GL[ch].split('|')
        for j,r in enumerate(g):
            for i,k in enumerate(r):
                if k=='#': d.rectangle((x+i*s,y+j*s,x+i*s+s-1,y+j*s+s-1),fill=c)
        x+=(len(g[0])+1)*s
    return x
wid=lambda t,s=1:sum((len(GL[c].split('|')[0])+1)*s for c in t)-s
B,BL,BD,BDD=(182,96,44),(206,122,62),(150,72,34),(112,50,28)
ST,STL,STD=(150,146,142),(214,212,206),(92,86,86)
WH,WHD,WHDD=(246,242,232),(222,212,194),(176,164,144)
rr=lambda d,b,**k:d.rectangle(b,**k)
def burl(im,a,y0,b,y1,seed=1):
    d=ImageDraw.Draw(im); rr(d,(a,y0,b,y1),fill=B); r=random.Random(seed+a)
    for _ in range((b-a)*(y1-y0)//16):
        x,y=r.randrange(a,b),r.randrange(y0,y1+1); c=r.choice((BL,BD,BD,(168,84,38))); d.line((x,y,min(b,x+r.choice((0,1,2))),y),fill=c)
        if r.random()<.4 and y<y1: d.point((x,y+1),fill=c)
def strips(im,a,b,ys=(40,90),vs=()):
    d=ImageDraw.Draw(im)
    for y in ys: d.line((a,y,b,y),fill=STL); d.line((a,y+1,b,y+1),fill=STD)
    for x in vs: rr(d,(x,13,x+1,121),fill=STD); d.line((x,13,x,121),fill=STL)
def glow(im,box,c,a,n=5,s=3):
    for i in range(n):
        l=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(l).rectangle((box[0]-i*s,box[1]-i,box[2]+i*s,box[3]+i*s),fill=c+(a,)); im.alpha_composite(l)
def ceiling(im):                                        # the white ceiling, its cove with the hidden light
    for x in range(0,W,96): im.paste(w5.crop((200,0,296,12)),(x,0))
def skirting(im,c=(96,92,90)):
    d=ImageDraw.Draw(im); rr(d,(0,122,W,127),fill=c); d.line((0,122,W,122),fill=STL)
def cream(im):
    for x in range(0,W,96): im.paste(w5.crop((200,0,296,128)),(x,0))
def pictureframes(im):
    d=ImageDraw.Draw(im)
    for x in (159,296,392,565):                         # gold frames round the four posters, a picture light over each
        glow(im,(x-4,50,x+25,54),(255,226,160),13,6,2); d=ImageDraw.Draw(im)
        rr(d,(x-4,50,x+25,86),fill=(120,78,34)); rr(d,(x-4,50,x+24,85),fill=(222,176,92)); rr(d,(x-2,52,x+23,84),fill=(236,226,204)); rr(d,(x+5,46,x+16,47),fill=(240,204,120)); d.line((x+10,48,x+10,49),fill=(150,110,50))
def slats(im,a,b):
    d=ImageDraw.Draw(im); t=w5.crop((726,12,870,128)); x=a
    while x<=b: w=min(144,b-x+1); im.paste(t.crop((0,0,w,116)),(x,12)); x+=144
def route(im,cx,cy,w=62,h=34,k=0):
    d=ImageDraw.Draw(im); a,y=cx-w//2,cy-h//2; glow(im,(a-2,y-2,a+w+2,y+h+2),(110,170,240),10,4); d=ImageDraw.Draw(im)
    rr(d,(a-3,y-3,a+w+2,y+h+2),fill=(38,30,36)); rr(d,(a,y,a+w-1,y+h-1),fill=(58,120,206)); 
    land=[[(0,0),(22,0),(16,8),(20,14),(12,20),(8,30),(0,33)],[(30,0),(61,0),(61,7),(44,9),(32,6)],[(38,14),(61,12),(61,24),(48,26),(40,20)],[(22,33),(30,29),(46,30),(61,28),(61,33)]] if k==0 else [[(0,0),(30,0),(22,10),(8,14),(0,12)],[(40,0),(61,0),(61,20),(52,14),(44,8)],[(0,24),(14,20),(26,26),(30,33),(0,33)],[(42,27),(61,25),(61,33),(40,33)]]
    for p in land: d.polygon([(a+x,y+v) for x,v in p],fill=(150,206,150))
    pts=[(24,26),(28,18),(34,10),(46,11),(33,20)] if k==0 else [(34,28),(34,16),(26,16),(38,12),(50,22)]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=max(abs(x1-x0),abs(y1-y0))
        for i in range(0,n,2): d.point((a+x0+(x1-x0)*i//n,y+y0+(y1-y0)*i//n),fill=(255,255,255))
    for x,v in pts: rr(d,(a+x-1,y+v-1,a+x,y+v),fill=(255,226,96))
def counter(im,a,b):                                     # Guest Services' own, longer
    s=ctr.crop((8,12,104,51)); y=H-39; x=a
    while x<b: w=min(96,b-x); im.alpha_composite(s.crop((0,0,w,39)),(x,y)); x+=96
    d=ImageDraw.Draw(im); rr(d,(a-3,y,b+2,y+2),fill=(74,72,72)); d.line((a-3,y,b+2,y),fill=(120,118,116)); rr(d,(a-1,y+3,b,y+4),fill=(222,170,74))
    for x in (a,b-1): d.line((x,y+5,x,H-1),fill=(96,86,80))
    for x in (a+34,(a+b)//2+6,b-40): im.alpha_composite(ctr.crop((16,0,34,13)),(x,y-12))
    rack(im,a+84,y-1)
def rack(im,x,y):
    d=ImageDraw.Draw(im)
    for i,c in enumerate(((226,98,70),(86,170,190),(240,200,90))): rr(d,(x+i*7,y-8,x+i*7+5,y),fill=c); d.line((x+i*7,y-8,x+i*7+5,y-8),fill=WH)
def globe(im,x,y):
    d=ImageDraw.Draw(im); d.ellipse((x-6,y-15,x+6,y-3),fill=(70,140,206),outline=(40,70,120)); rr(d,(x-3,y-12,x+1,y-9),fill=(140,196,120)); rr(d,(x,y-7,x+3,y-5),fill=(140,196,120)); rr(d,(x-4,y-2,x+4,y),fill=(200,160,80))
def litsign(im,cx,y,t):
    w=wid(t)+12; d=ImageDraw.Draw(im); glow(im,(cx-w//2,y,cx+w//2,y+10),(255,255,255),8,3); d=ImageDraw.Draw(im); rr(d,(cx-w//2,y,cx+w//2,y+10),fill=(98,85,101)); rr(d,(cx-w//2+1,y+1,cx+w//2-1,y+9),fill=(46,34,47)); word(d,cx-w//2+6,y+3,t,(255,255,255))
def brass(im,cx,y):
    d=ImageDraw.Draw(im)
    for i,t in enumerate(('RESTAURANT','RESERVATIONS')):
        x=cx-wid(t,2)//2 if False else cx-40
        word(d,x+1,y+i*12+1,t,BDD,2); word(d,x,y+i*12,t,(250,222,150),2)
def resdesk(im,cx=1454):                                 # the padded counter, its black marble top at the same height and width as now
    d=ImageDraw.Draw(im); a,b=cx-28,cx+28
    for y in range(H-34,H):
        t=(y-(H-34))/33; k=int(3*math.sin(math.pi*min(1,t*1.0))); x0,x1=a+2-k,b-2+k
        for x in range(x0,x1+1):
            u=(x-x0)/(x1-x0); s=.72+.42*math.sin(math.pi*(u*.8+.12))
            c=(150,138,128); d.point((x,y),fill=tuple(min(255,int(v*s)) for v in c))
    for x in (cx-10,cx+12): d.line((x,H-33,x,H-1),fill=(92,82,78)); d.line((x+1,H-33,x+1,H-1),fill=(178,166,154))
    d.line((a,H-17,b,H-17),fill=(92,82,78)); d.line((a,H-16,b,H-16),fill=(178,166,154))
    rr(d,(a-3,H-38,b+3,H-35),fill=(34,28,34)); d.line((a-1,H-38,b+1,H-38),fill=(132,126,136)); d.line((a-1,H-34,b+1,H-34),fill=(222,170,74))
def columns(im,xs):
    for x in xs: im.alpha_composite(col,(x-17,0))
def granite(im,a,b):
    d=ImageDraw.Draw(im); rr(d,(a,13,b,121),fill=(34,30,40))
    for i in range(0,b-a,1):
        for y in range(13,122):
            if (i+y)%37<4: d.point((a+i,y),fill=(52,48,62))
    for x in (a,b): rr(d,(x-1,13,x+1,121),fill=STD); d.line((x,13,x,121),fill=STL)
def post(im,x):
    d=ImageDraw.Draw(im); rr(d,(x-2,13,x+2,121),fill=STD); d.line((x-1,13,x-1,121),fill=(240,240,240)); d.line((x,13,x,121),fill=STL)
def view(hz=70):
    v=Image.new('RGB',(W,H)); d=ImageDraw.Draw(v)
    for y in range(H):
        t=y/hz if y<hz else (y-hz)/(H-hz); P,Q=((178,222,250),(206,236,252)) if y<hz else ((148,206,236),(104,174,222))
        d.line((0,y,W,y),fill=tuple(int(a+(b-a)*t) for a,b in zip(P,Q)))
    r=random.Random(4)
    for a,b in ((330,380),(470,530),(1600,1680)):
        for x in range(a,b): h=min(int(5+2*math.sin(x*.7)+2*math.sin(x*.23)),(x-a)//3+1,(b-x)//3+1); d.line((x,hz-h,x,hz-1),fill=(124,160,158))
    for _ in range(700): x,y=r.randrange(W),r.randrange(hz+2,H); d.line((x,y,x+r.choice((1,2,3)),y),fill=(190,228,246))
    return v
V=view()
def window(im,a,b,y0=26,y1=92):
    d=ImageDraw.Draw(im); rr(d,(a-5,y0-5,b+5,y1+5),fill=BDD); rr(d,(a-4,y0-4,b+4,y1+4),fill=BL); rr(d,(a-1,y0-1,b+1,y1+1),fill=(70,60,60)); im.paste(V.crop((a,y0,b+1,y1+1)),(a,y0)); d=ImageDraw.Draw(im)
    n=max(2,round((b-a)/36))
    for i in range(1,n): x=a+(b-a)*i//n; rr(d,(x-1,y0,x+1,y1),fill=BL); d.line((x+2,y0,x+2,y1),fill=BDD)
    rr(d,(a-7,y1+5,b+7,y1+7),fill=BL); d.line((a-7,y1+8,b+7,y1+8),fill=BDD)
COLS=(22,240,480,668,802,1180,1330,1556,1690,1898)
DESK=(820,1162)
def excursions(im,sign=15):
    slats(im,DESK[0],DESK[1]); route(im,902,56,k=0); route(im,1082,56,k=1); counter(im,868,1120); litsign(im,992,sign,'SHORE EXCURSIONS')
def Rr():
    im=Image.new('RGBA',(W,H)); burl(im,0,12,W-1,127); strips(im,0,W,vs=(90,350,545,640,776,1256,1622,1800)); skirting(im); ceiling(im)
    excursions(im); pictureframes(im); granite(im,1500,1540); post(im,1346); brass(im,1414,43); resdesk(im); columns(im,COLS); return im
def Ss():
    im=Image.new('RGBA',(W,H)); cream(im); excursions(im,15); pictureframes(im)
    burl(im,1330,12,1556,127); strips(im,1330,1556); d=ImageDraw.Draw(im); rr(d,(1330,122,1556,127),fill=(96,92,90)); im.paste(Image.new('RGBA',(0,0)),(0,0))
    for x in range(1330,1556,113): im.paste(w5.crop((200,0,313,12)),(x,0))
    for p,q in ((1204,1306),(1580,1666),(1714,1874)): window(im,p,q)
    brass(im,1414,43); resdesk(im); columns(im,COLS); return im
def Tt():
    im=Image.new('RGBA',(W,H)); burl(im,0,12,W-1,127); strips(im,0,W,ys=(106,),vs=(90,640,776,1256)); skirting(im); ceiling(im)
    excursions(im); pictureframes(im)
    for a,b in ((52,128),(204,0),(448,0)):
        if b>a: window(im,a,b)
    window(im,328+6,380); window(im,434,548) if False else None
    window(im,1204,1306); window(im,1580,1666); window(im,1714,1874)
    granite(im,1500,1540); post(im,1346); brass(im,1414,43); resdesk(im); columns(im,(22,240,480,668,802,1180,1330,1556,1690,1898)); return im
def floor(out,kind):
    d=ImageDraw.Draw(out)
    if kind=='marble':
        rr(d,(0,128,W,131),fill=(226,216,198)); d.line((0,131,W,131),fill=(158,146,130))
        for x in range(0,W,40): d.line((x,128,x,131),fill=(176,164,146))
        r=random.Random(3)
        for _ in range(500): x=r.randrange(W); d.line((x,128+r.randrange(3),x+3,128+r.randrange(3)),fill=(242,236,222))
def finish(im,hx,kind):
    out=Image.new('RGBA',(W,138)); out.paste(im,(0,0)); out.paste(now.crop((0,128,W,138)),(0,128)); floor(out,kind)
    out.paste(now.crop((0,0,6,128)),(0,0)); out.paste(now.crop((W-6,0,W,128)),(W-6,0)); out.alpha_composite(fore)
    for x in hx: out.alpha_composite(her,(x-42,H+1-84))
    return out

if __name__=='__main__':
    im=Ss(); im.save('room_5U.png'); o=finish(im,(60,790,1240),'carpet').convert('RGB'); o.save('r_5U.png')
    S=Image.new('RGB',(1280,4*276+12)); 
    for i,a in enumerate((820,1280)): S.paste(o.crop((a,0,a+640,138)).resize((1280,276),0),(0,i*282))
    S.crop((0,0,1280,558)).save('r_5U_2.png')
