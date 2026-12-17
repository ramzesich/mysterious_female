import os, random, math
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__))+'/'
W,HT=384,128
def h(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def mix(a,b,k): return tuple(int(round(x+(y-x)*k)) for x,y in zip(a,b))
MAHO,MAHO_L,MAHO_D=h('#5d2a22'),h('#7a3b2c'),h('#3c1a18')
CHAMP,CHAMP_L,CHAMP_D=h('#b8a078'),h('#dcc9a0'),h('#7f6a48')
CREAM=h('#e6dec8'); COVE=h('#fff3cf')
def art(d,x,y,w,hh,kind,seed):
    r=random.Random(seed); pal={'grey':('#4d4b50','#6f6c6e','#9a958c','#c9c2a6'),'amber':('#6b4a1e','#a8782c','#d7ac52','#f3dfa6'),'sand':('#8b7a66','#b7a284','#d9c8aa','#efe4cf'),'blue':('#2f4460','#4d6f94','#86a7bd','#d5dfe0')}[kind]
    P=[h(c) for c in pal]
    d.rectangle((x,y,x+w-1,y+hh-1),fill=h('#8d8270')); d.line((x,y,x+w-1,y),fill=h('#d9cfb4')); d.rectangle((x+1,y+1,x+w-2,y+hh-2),fill=P[1])
    im=d._image; px=im.load()
    a,b,c=r.uniform(.08,.2),r.uniform(.05,.16),r.uniform(0,6); a2,b2=r.uniform(-.25,.25),r.uniform(.1,.3)
    for j in range(y+2,y+hh-2):
        for i in range(x+2,x+w-2):
            u,v=i-x,j-y; q=math.sin(a*u*1.6+b*v+c)+math.sin(a2*u+b2*v+c*2)+.5*math.sin(.4*u-.3*v+c)
            px[i,j]=P[0] if q<-.7 else P[1] if q<.35 else P[2] if q<1.35 else P[3]
def cloth(d,x0,x1,y0,y1,base):
    for y in range(y0,y1):
        k=max(0,1-(y-y0)/34); c=mix(base,h('#f2dfbb'),.55*k)
        d.line((x0,y,x1-1,y),fill=c)
    d.line((x0,y0,x0,y1-1),fill=mix(base,(255,255,255),.28)); d.line((x1-1,y0,x1-1,y1-1),fill=mix(base,(0,0,0),.22))
    d.line((x0,y1-1,x1-1,y1-1),fill=mix(base,(0,0,0),.3))
def mirror(d,x,w,y0,y1):
    d.rectangle((x,y0,x+w-1,y1-1),fill=h('#474a58')); d.line((x,y0,x,y1-1),fill=MAHO); d.line((x+w-1,y0,x+w-1,y1-1),fill=MAHO_D)
    for y in range(y0+4,y1-4,27): d.rectangle((x+2,y,x+3,y+9),fill=h('#7d8494')); d.point((x+w-3,y+14),fill=h('#f7e6b0'))
def cove(d,x0,x1):
    d.rectangle((x0,0,x1-1,5),fill=h('#cfc6b4')); d.line((x0,5,x1-1,5),fill=h('#9d937f')); d.rectangle((x0,6,x1-1,8),fill=COVE)
def rail(d,x0,x1,y):
    d.line((x0,y,x1-1,y),fill=h('#d98a4a')); d.line((x0,y+1,x1-1,y+1),fill=h('#a4532a')); 
def base(d,x0,x1,c=CREAM,hh=6):
    d.rectangle((x0,HT-hh,x1-1,HT-1),fill=c); d.line((x0,HT-hh,x1-1,HT-hh),fill=mix(c,(255,255,255),.5)); d.line((x0,HT-1,x1-1,HT-1),fill=mix(c,(0,0,0),.35))
def coral(d,x0,x1,y0,y1,seed=1):
    r=random.Random(seed); C=h('#b9512f')
    d.rectangle((x0,y0,x1-1,y1-1),fill=C); 
    for _ in range((x1-x0)*(y1-y0)//14): d.point((r.randrange(x0,x1),r.randrange(y0,y1)),fill=r.choice([h('#a24428'),h('#cc6a44'),h('#c9613b')]))
    for k in (0.28,): 
        xx=int(x0+(x1-x0)*k)
        for y in range(y0,y1): 
            q=xx+(y1-y)//6
            for dx in range(3):
                if x0<=q+dx<x1: d.point((q+dx,y),fill=h('#d98263'))
    d.line((x0,y0,x0,y1-1),fill=CHAMP_L); d.line((x1-1,y0,x1-1,y1-1),fill=CHAMP_D)
def marble(d,x0,x1,y0,y1,seed=2):
    r=random.Random(seed); d.rectangle((x0,y0,x1-1,y1-1),fill=h('#e9e4d8'))
    for _ in range(9):
        x,y=r.randrange(x0,x1),r.randrange(y0,y1)
        for _ in range(26):
            if x0<=x<x1 and y0<=y<y1: d.point((x,y),fill=r.choice([h('#cdc6b4'),h('#d8d1c1')]))
            x+=r.choice((0,1,1)); y+=r.choice((1,1,0,-1))
    for y in range(y0+20,y1,24): d.line((x0,y,x1-1,y),fill=h('#c9c2b2'))
def lift(d,cx,look):
    x0,x1=cx-22,cx+22; top=HT-92
    A,L,D=(CHAMP,CHAMP_L,CHAMP_D) if look!='marble' else (h('#a9a49a'),h('#d8d4ca'),h('#716c64'))
    d.rectangle((x0,top,x1-1,HT-1),fill=A); 
    for x in (x0,x0+3,x1-4,x1-1): d.line((x,top,x,HT-1),fill=D if x in(x0+3,x1-1) else L)
    d.rectangle((x0,top,x1-1,top+14),fill=mix(A,(0,0,0),.08)); d.line((x0,top,x1-1,top),fill=L); d.line((x0,top+14,x1-1,top+14),fill=D)
    d.rectangle((cx-18,HT-76,cx+17,HT-1),fill=h('#9c9288'))
    for x in range(cx-18,cx+18):
        u=abs((x-cx+.5)%18-9)/9; c=mix(h('#b9aea0'),h('#7d736a'),u)
        d.line((x,HT-76,x,HT-1),fill=c)
    d.line((cx-1,HT-76,cx-1,HT-1),fill=h('#453f3c')); d.line((cx-18,HT-76,cx+17,HT-76),fill=h('#453f3c')); d.ellipse((cx-31,HT-50,cx-23,HT-42),fill=h('#ae2334'))
def flight(deck,old=False):
    """back (steps) and front (glass, rail) of the flight up from this deck, on hall coordinates."""
    if deck==12: return None
    b=Image.new('RGBA',(W,HT)); f=Image.new('RGBA',(W,HT)); D=ImageDraw.Draw(b); R=ImageDraw.Draw(f)
    xb,xt=(64,240) if deck%2==0 else (240,64); n=18
    at=lambda t:(round(xb+(xt-xb)*t),round(HT-144*t))
    s=1 if xt>xb else -1
    # the cream stringer: one straight band, the treads lying over it
    for i in range(n*10):
        x,y=at(i/(n*10)); D.line((x,y+1,x,y+10),fill=h('#e8dfc6')+(255,)); D.point((x,y+10),fill=h('#a8997a')+(255,)); D.point((x,y+9),fill=h('#cbbf9f')+(255,))
    for i in range(n):
        x0,y0=at(i/n); x1,y1=at((i+1)/n); a,c=min(x0,x1),max(x0,x1)
        D.rectangle((a,y1,c-1,y0),fill=h('#d6cbb0')+(255,)); D.rectangle((a-(s>0),y1,c-1+(s<0),y1+2),fill=h('#27304f')+(255,)); D.line((a,y1,c-1,y1),fill=h('#3f5f96')+(255,))
    R.polygon([at(0)]+[at(1)]+[(at(1)[0],at(1)[1]-22),(at(0)[0],at(0)[1]-22)],fill=(190,215,220,46))
    for i in range(0,n+1,3):
        x,y=at(i/n); R.line((x,y-21,x,y),fill=h('#d9a43b')+(255,)); R.line((x+1,y-21,x+1,y),fill=h('#8f6a24')+(255,))
    for o,c in ((-23,'#f0a866'),(-22,'#cd683d'),(-21,'#8e4426')):
        for i in range(177): x,y=at(i/176); R.point((x,y+o),fill=h(c)+(255,))
    return b,f
def directory(d):
    x,y,w,hh=17,HT-72,26,42
    d.rectangle((x,y,x+w-1,y+hh-1),fill=h('#d9a43b')); d.rectangle((x+2,y+2,x+w-3,y+hh-3),fill=h('#27346b')); d.rectangle((x+3,y+3,x+w-4,y+8),fill=h('#4d65b4')); d.rectangle((x+4,y+12,x+w-5,y+16),fill=(255,255,255))
    for i in range(7): d.line((x+4,y+20+int(i*2.5),x+9+(i*5)%9,y+20+int(i*2.5)),fill=h('#c7dcd0'))
PAN=[11,57,103,149,195]
def H1(deck,core):
    im=Image.new('RGB',(W,HT),MAHO); d=ImageDraw.Draw(im); kind={'forward':'grey','midship':'amber','aft':'blue'}[core]
    for x in PAN: cloth(d,x,x+38,9,HT-6,h('#b79c82'))
    mirror(d,0,11,9,HT-6)
    for x in PAN: mirror(d,x+38,8,9,HT-6)
    for k,x in enumerate(PAN):
        if k==0 and deck in (8,9,10): directory(d)
        else: art(d,x+5,HT-84,28,30,kind,deck*10+k+{'forward':0,'midship':100,'aft':200}[core])
    rail(d,0,241,HT-34); base(d,0,241)
    d.rectangle((241,6,247,HT-1),fill=CHAMP); d.line((241,6,241,HT-1),fill=CHAMP_L); d.line((247,6,247,HT-1),fill=CHAMP_D)
    coral(d,248,384,9,HT-6,3); base(d,248,384); lift(d,288,'ch'); cove(d,0,384)
    return im
def H2(deck,core):
    im=Image.new('RGB',(W,HT),MAHO); d=ImageDraw.Draw(im); kind={'forward':'sand','midship':'amber','aft':'grey'}[core]
    xs=[(6,52),(60,100),(104,140),(144,180),(184,224),(232,258),(318,376)]
    for a,b in xs: cloth(d,a,b,9,HT-6,h('#c2a98e'))
    for x,w in ((52,8),(100,4),(140,4),(180,4),(224,8),(0,6),(376,8)): mirror(d,x,w,9,HT-6)
    for k,(x,w) in enumerate(((66,28),(108,28),(148,28),(190,28))): art(d,x,HT-104,w,58,kind,deck*7+k+{'forward':0,'midship':100,'aft':200}[core])
    if deck in (8,9,10): directory(d)
    else: art(d,16,HT-82,28,34,kind,deck*7+9)
    rail(d,0,258,HT-34); base(d,0,384)
    coral(d,258,318,9,HT,5); lift(d,288,'ch'); cove(d,0,384)
    return im
def H3(deck,core):
    im=Image.new('RGB',(W,HT),MAHO); d=ImageDraw.Draw(im); kind={'forward':'blue','midship':'sand','aft':'amber'}[core]
    r=random.Random(4)
    for x in range(0,248):
        c=mix(MAHO,r.choice([MAHO_L,MAHO_D,MAHO]),.35); d.line((x,9,x,HT-7),fill=c)
    for x in PAN:
        d.rectangle((x-2,16,x+39,HT-14),outline=MAHO_D); d.line((x-1,17,x+39,17),fill=MAHO_L); d.line((x-1,17,x-1,HT-14),fill=MAHO_L)
    d.rectangle((0,12,247,13),fill=MAHO_L)
    for k,x in enumerate(PAN):
        if k==0 and deck in (8,9,10): directory(d)
        elif k in (0,2,4): art(d,x+3,HT-86,32,36,kind,deck*9+k+{'forward':0,'midship':100,'aft':200}[core])
        else:
            d.rectangle((x+16,HT-80,x+21,HT-64),fill=h('#f7e3b0')); d.rectangle((x+17,HT-63,x+20,HT-60),fill=h('#b08a2e')); d.rectangle((x+17,HT-84,x+20,HT-81),fill=h('#b08a2e'))
    rail(d,0,247,HT-34); base(d,0,248)
    marble(d,248,384,9,HT-6,6); base(d,248,384,h('#8f887c')); d.rectangle((246,9,248,HT-1),fill=h('#b08a2e')); lift(d,288,'marble'); cove(d,0,384)
    return im
def compose(core,deck,fn):
    w=Image.open(H+f'w_{core}_{deck}.png').convert('RGBA'); f=Image.open(H+f'f_{core}_{deck}.png').convert('RGBA')
    hall=fn(deck,core).convert('RGBA'); fl=flight(deck)
    if fl:
        for p in fl: hall.alpha_composite(p)
    out=w.copy(); X,Y=48,195-128
    # keep the game's doors at either end (8 px)
    out.paste(hall.crop((5,0,379,128)),(X+5,Y))
    ff=f.copy()
    ff.paste((0,0,0,0),(0,0,480,67)); ff.paste((0,0,0,0),(0,203,480,270)); out.alpha_composite(ff)
    return out.convert('RGB').crop((0,50,480,215))
if __name__=='__main__':
    FONT=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18)
    views=[('midship',8),('forward',7),('aft',6),('forward',12)]
    def lab(im,t):
        d=ImageDraw.Draw(im); w=d.textlength(t,font=FONT); d.rectangle((4,4,14+w,28),fill=(20,20,24)); d.text((9,5),t,font=FONT,fill=(255,220,90)); return im
    for name,fn in (('now',None),('HA',H1),('HB',H2),('HC',H3)):
        s=Image.new('RGB',(1940,680),(30,30,34))
        for k,(c,dk) in enumerate(views):
            im=(Image.open(H+f'w_{c}_{dk}.png').convert('RGB').crop((0,50,480,215)) if fn is None else compose(c,dk,fn)).resize((960,330),0)
            s.paste(lab(im,f'{name}  {c} hall, deck {dk}'),((k%2)*970+5,(k//2)*340+5))
        s.save(H+f'r_{name}.png')
