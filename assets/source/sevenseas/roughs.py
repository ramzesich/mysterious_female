import math,random,os
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R='C:/Users/ramze/Development/mysterious_female-refine/'
W,H=2336,128
T=[318,528,740,950,1739,1949]; PANEL=1352
now=Image.open('now.png').convert('RGBA').crop((0,32,W,32+138))
fore=Image.open('fore.png').convert('RGBA').crop((0,18,W,156))
import numpy as np
q=np.array(fore); m=(q[...,0]>110)&(q[...,2]>110)&(q[...,1]<q[...,0]*.75)&(q[...,1]<q[...,2]*.75)&(q[...,3]>0); m[:,:2255]=0; q[m]=(62,53,70,255); fore=Image.fromarray(q)
her=Image.open(R+'assets/sprites/her.png').convert('RGBA').crop((0,0,84,84))
WH,WHD,WHDD=(242,238,228),(214,206,192),(168,158,144)
TP,TPL,TPD=(206,190,170),(220,206,188),(184,166,146)      # the stair hall's wall, and inside its mouldings
TR,TRL,TRD=(224,204,168),(236,220,190),(196,172,134)      # travertine
GO,GOD,GOL=(214,164,82),(150,102,48),(250,220,144)
MA,MAD,MAL,MAH=(122,44,34),(78,26,26),(158,70,48),(214,128,92)
PEACH,PEACHL=(246,188,138),(255,218,176)
BL=[(28,84,122),(46,116,160),(72,150,196),(112,182,220),(160,212,238),(214,238,250)]
def rr(d,b,**k): d.rectangle(b,**k)
def view(hz=70):
    v=Image.new('RGB',(W,H)); d=ImageDraw.Draw(v)
    for y in range(H):
        t=y/hz if y<hz else (y-hz)/(H-hz)
        A,B=((178,222,250),(206,236,252)) if y<hz else ((148,206,236),(104,174,222))
        d.line((0,y,W,y),fill=tuple(int(a+(b-a)*t) for a,b in zip(A,B)))
    r=random.Random(4)
    for a,b in ((280,420),(700,820),(1690,1800)):
        for x in range(a,b):
            h=min(int(5+2*math.sin(x*.7)+2*math.sin(x*.23)),(x-a)//3+1,(b-x)//3+1); d.line((x,hz-h,x,hz-1),fill=(124,160,158))
    for _ in range(700): x,y=r.randrange(W),r.randrange(hz+2,H); d.line((x,y,x+r.choice((1,2,3)),y),fill=(190,228,246))
    return v.convert('RGBA')
V=view()
def glass(w,h,sky=.3,seed=2,flow=1.0,x0=0):
    """The lit wave glass: a peach sky, the waves' bands of curved strips, each leaded."""
    im=Image.new('RGB',(w,h)); p=im.load(); n=5 if h>50 else 2
    def crest(k,x): 
        b=h*(sky+(1-sky)*k/n); a=(h*.07 if h>50 else h*.12)
        return b+a*math.sin((x+x0)/ (46+9*k)+k*1.9)+a*.6*math.sin((x+x0)/(23+5*k)+k)
    for x in range(w):
        cs=[crest(k,x) for k in range(n)]+[h+9]
        for y in range(h):
            if y<cs[0]:
                t=abs(((x+x0)%22)-11)/11; p[x,y]=tuple(int(a+(b-a)*(1-t)) for a,b in zip(PEACH,PEACHL)); continue
            k=max(i for i in range(n) if y>=cs[i]); t=(y-cs[k])/max(6,cs[k+1]-cs[k])
            s=(1 if k%2 else -1); u=(x+x0)+s*flow*(26*t*t+9*t)+k*13; sw=9 if h>50 else 8; q=int(u//sw); f=u-q*sw
            r=random.Random(q*31+k*7+seed); c=BL[min(5,max(0,int(r.gauss(1.6+k*.55,1.1))))]
            if y-cs[k]<1 or f<1: c=tuple(int(v*.62) for v in BL[1])
            p[x,y]=c
    return im.convert('RGBA')
def ceiling(im,base,line,lamp,top):
    d=ImageDraw.Draw(im); rr(d,(0,0,W,9),fill=base); d.line((0,0,W,0),fill=line)
    for x in range(0,W,44): rr(d,(x,1,x+7,2),fill=line); rr(d,(x+20,7,x+24,8),fill=GOD); rr(d,(x+21,7,x+23,8),fill=lamp)
    for y,c in top: d.line((0,y,W,y),fill=c)
def mould(d,a,y0,b,y1,fill):
    rr(d,(a,y0,b,y1),fill=WHD); rr(d,(a+1,y0+1,b,y1),fill=WH); rr(d,(a+2,y0+2,b-2,y1-2),fill=fill); d.line((a+2,y0+2,b-2,y0+2),fill=WHDD); d.line((a+2,y0+2,a+2,y1-2),fill=WHDD)
def weave(im,a,y0,b,y1,c):
    r=random.Random(a); d=ImageDraw.Draw(im)
    for _ in range((b-a)*(y1-y0)//26):
        x,y=r.randrange(a,b),r.randrange(y0,y1); d.line((x,y,min(b-1,x+2),y),fill=c)
def wcol(im,cx,w=18,top=13):
    d=ImageDraw.Draw(im); x0=cx-w//2
    for i in range(w):
        t=i/(w-1); c=WHDD if t<.05 or t>.95 else (252,250,244) if .18<t<.42 else WH if t<.66 else WHD if t<.86 else (196,186,172)
        d.line((x0+i,top,x0+i,H-1),fill=c)
    for y,h,e in ((top,4,3),(top+5,1,1),(H-19,2,1)): rr(d,(x0-e,y,x0+w-1+e,y+h-1),fill=WH); d.line((x0-e,y+h,x0+w-1+e,y+h),fill=WHDD)
    rr(d,(x0-3,H-16,x0+w+2,H-1),fill=MA); d.line((x0-3,H-16,x0+w+2,H-16),fill=MAH); d.line((x0+1,H-15,x0+1,H-1),fill=MAL)
def mcol(im,cx,w=22,top=13):
    d=ImageDraw.Draw(im); x0=cx-w//2
    for i in range(w):
        t=i/(w-1); c=MAD if t<.07 or t>.93 else MA
        if .16<t<.28: c=MAL
        if .28<=t<.36: c=MAH
        if .74<t<=.93: c=(98,34,30)
        d.line((x0+i,top,x0+i,H-1),fill=c)
    for y in (top,H-7): rr(d,(x0-1,y,x0+w,y+2),fill=GO); d.line((x0-1,y+3,x0+w,y+3),fill=GOD)
def pane(im,a,y0,b,y1):
    im.paste(V.crop((a,y0,b+1,y1+1)),(a,y0)); d=ImageDraw.Draw(im)
    for k in range(5): d.line((a+12+k,y0+20-k*4,a+12+k,y0+24-k*4),fill=(236,248,255))
def swag(im,a,b,y,drop=13,tail=40):
    d=ImageDraw.Draw(im); n=2; w=(b-a)/n
    for i in range(n):
        for x in range(int(a+i*w),int(a+(i+1)*w)):
            t=(x-a-i*w)/w; h=int(4+drop*math.sin(math.pi*t))
            for k in range(h): q=(k+int(4*math.sin(math.pi*t)))%4; d.point((x,y+k),fill=(GOL if q==0 else GO if q<3 else GOD))
    for s in (-1,1):
        for i in range(10):
            x=(a-3+i) if s<0 else (b+2-i); h=tail-(i*2); d.line((x,y,x,y+h),fill=(GO,GOD,GO,GOL)[i%4])
    rr(d,(a-5,y-3,b+4,y-1),fill=MA); d.line((a-5,y-3,b+4,y-3),fill=MAH)
def window(im,cx,w,y0,y1,fr=WH,fd=WHDD,bars=True):
    d=ImageDraw.Draw(im); a,b=cx-w//2,cx+w//2
    rr(d,(a-5,y0-5,b+5,y1+5),fill=fd); rr(d,(a-4,y0-5,b+4,y1+4),fill=fr); rr(d,(a-1,y0-1,b+1,y1+1),fill=(70,72,80)); pane(im,a,y0,b,y1); d=ImageDraw.Draw(im)
    if bars: 
        for x in (a+w//3,b-w//3): rr(d,(x-1,y0,x+1,y1),fill=fr); d.line((x+2,y0,x+2,y1),fill=fd)
    rr(d,(a-8,y1+5,b+8,y1+7),fill=fr); d.line((a-8,y1+8,b+8,y1+8),fill=fd)
def glow(im,box,c,a,n=5):
    for i in range(n):
        l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).rectangle((box[0]-i*3,box[1]-i*3,box[2]+i*3,box[3]+i*3),fill=c+(a,)); im.alpha_composite(l)
def wave_panel(im,cx,w=178,y0=15,y1=104):
    glow(im,(cx-w//2-3,y0,cx+w//2+3,y1+3),(255,236,206),16); d=ImageDraw.Draw(im); a=cx-w//2
    rr(d,(a-6,y0-2,a+w+5,y1+5),fill=WHDD); rr(d,(a-5,y0-2,a+w+4,y1+4),fill=WH); rr(d,(a-2,y0-1,a+w+1,y1+1),fill=(30,32,42))
    im.paste(glass(w,y1-y0+1),(a,y0)); d=ImageDraw.Draw(im)
    for i in range(1,5): d.line((a+w*i//5,y0,a+w*i//5,y1),fill=(34,38,50)); 
    for i in range(1,5): yy=y0+(y1-y0)*i//5; d.line((a,yy,a+w,yy),fill=(34,38,50))
def sconce(im,x,y=44):
    glow(im,(x-3,y-2,x+3,y+6),(255,200,120),20,5); d=ImageDraw.Draw(im); rr(d,(x-1,y+6,x+1,y+14),fill=GO)
    for i in range(-4,5): d.line((x+i,y-2+abs(i)//2,x+i,y+6-abs(i)//2),fill=(255,240,200) if i%2 else (255,206,140))
def icicle(im,cx,y=13):
    glow(im,(cx-24,y+2,cx+24,y+10),(255,224,160),14,5); d=ImageDraw.Draw(im); rr(d,(cx-30,y,cx+30,y+2),fill=GO); rr(d,(cx-30,y+3,cx+30,y+3),fill=GOD)
    for i in range(-5,6): x=cx+i*6; h=13-abs(i); rr(d,(x-1,y+4,x+1,y+h),fill=(255,246,214)); d.line((x,y+h+1,x,y+h+3),fill=(250,214,140))
def menucase(im,cx,y=46):
    d=ImageDraw.Draw(im); rr(d,(cx-17,y,cx+17,y+25),fill=GOD); rr(d,(cx-16,y,cx+16,y+24),fill=GO); rr(d,(cx-14,y+2,cx+14,y+22),fill=(104,98,92)); d.line((cx-14,y+3,cx+14,y+3),fill=GOL)
    for i in (-9,-3,3,9): rr(d,(cx+i-2,y+7,cx+i+2,y+19),fill=WH)
def dado_tr(im,y=92):
    d=ImageDraw.Draw(im); rr(d,(0,y,W,H),fill=TR); r=random.Random(5)
    for row,yy in enumerate(range(y+3,H,11)):
        d.line((0,yy+10,W,yy+10),fill=TRD)
        for x in range((row%2)*18,W,36): d.line((x,yy,x,yy+10),fill=TRD); d.line((x+1,yy,x+1,yy+9),fill=TRL)
    for _ in range(1500): x,yy=r.randrange(W),r.randrange(y+3,H); d.line((x,yy,x+2,yy),fill=r.choice((TRL,(212,190,152))))
    rr(d,(0,y,W,y+2),fill=WH); d.line((0,y+3,W,y+3),fill=WHDD)
def carpet(out):
    d=ImageDraw.Draw(out); rr(d,(0,128,W,131),fill=(34,42,78))
    for x in range(0,W,16):
        for dx,dy in ((0,2),(1,1),(2,1),(3,2),(4,2),(8,1),(9,2),(10,2),(11,1)): d.point((x+dx,128+dy),fill=(206,196,164))
def light_wall(im,splits,y0=17,y1=88):
    d=ImageDraw.Draw(im); rr(d,(0,10,W,H),fill=TP); rr(d,(0,10,W,12),fill=WH); d.line((0,13,W,13),fill=WHDD)
    for a,b in splits: mould(d,a,y0,b,y1,TPL); weave(im,a+3,y0+3,b-2,y1-2,TPD)
COLS=[212,423,634,845,1056,1240,1464,1634,1844,2060]
def K():
    im=Image.new('RGBA',(W,H)); light_wall(im,[]); 
    d=ImageDraw.Draw(im)
    for a,b in ((14,200),(1070,1226),(1478,1620),(2076,2254)): mould(d,a,18,b,86,TPL); weave(im,a+3,21,b-2,84,TPD)
    ceiling(im,(226,218,204),WHDD,(255,246,214),()); dado_tr(im); wave_panel(im,PANEL)
    for t in T: window(im,t,96,34,82); swag(im,t-54,t+54,20)
    for c in COLS: wcol(im,c)
    menucase(im,152,44); return im
def L():
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); rr(d,(0,10,W,H),fill=MA); r=random.Random(3)
    for _ in range(1400): x,y=r.randrange(W),r.randrange(14,H-20); d.line((x,y,x,y+r.randrange(8,26)),fill=(112,38,32) if r.random()<.6 else (134,52,38))
    for x in range(0,W,53): d.line((x,14,x,H),fill=MAD)
    ceiling(im,(196,158,128),(104,72,58),(255,246,214),((10,GO),(11,GOD),(12,MAD)))
    d=ImageDraw.Draw(im); y=92; rr(d,(0,y,W,H-6),fill=(176,206,212)); rr(d,(0,y-3,W,y-1),fill=MAL); d.line((0,y-3,W,y-3),fill=MAH)
    for k in range(6):
        for x in range(W): yy=int(y+3+k*5+2.4*math.sin(x/(15+3*k)+k)+1.4*math.sin(x/7+k*2)); d.point((x,yy),fill=(226,240,242)) if y<yy<H-6 else None
    rr(d,(0,H-6,W,H),fill=MAD); wave_panel(im,PANEL,y1=100)
    for t in T: window(im,t,100,30,80,fr=MAL,fd=MAD,bars=False); swag(im,t-56,t+56,19)
    for c in COLS: mcol(im,c)
    for x in (30,182,1096,1200,1504,1600,2110,2226): sconce(im,x)
    for x in (1155,1550): icicle(im,x)
    menucase(im,136,42); return im
def M():
    im=Image.new('RGBA',(W,H)); light_wall(im,[]); d=ImageDraw.Draw(im)
    for a,b in ((14,200),(1070,1226),(1478,1620),(2076,2254)): mould(d,a,42,b,86,TPL); weave(im,a+3,45,b-2,84,TPD)
    ceiling(im,(226,218,204),WHDD,(255,246,214),()); dado_tr(im)
    glow(im,(0,13,W,36),(255,236,206),16,4); d=ImageDraw.Draw(im); rr(d,(0,12,W,37),fill=WH); d.line((0,38,W,38),fill=WHDD); rr(d,(0,14,W,35),fill=(30,32,42)); im.paste(glass(W,20,sky=.42,seed=8,flow=.7),(0,15)); d=ImageDraw.Draw(im)
    for x in range(16,W,36): d.line((x,15,x,34),fill=(34,38,50))
    wave_panel(im,PANEL)
    for t in T: window(im,t,112,48,86)
    for c in COLS: wcol(im,c)
    menucase(im,152,50); return im
def finish(im,hx):
    out=Image.new('RGBA',(W,138)); out.paste(im,(0,0)); out.paste(now.crop((0,128,W,138)),(0,128)); carpet(out)
    out.paste(now.crop((0,0,6,128)),(0,0)); out.alpha_composite(fore)
    for x in hx: out.alpha_composite(her,(x-42,H+1-84))
    return out
if __name__=='__main__':
    f=ImageFont.truetype('arialbd.ttf',20); V3=(('5K  the stair hall: light panels, white columns',K),('5L  the real dining room: mahogany, gold swags',L),('5M  light walls, the waves all along the top',M))
    outs=[(n,finish(g(),(230,1180,2080)).convert('RGB')) for n,g in V3]
    for n,o in outs: o.save('r_'+n[:2]+'.png')
    for tag,a,b in (('1-entrance',0,640),('2-middle',1010,1650),('3-galley',1696,2336)):
        S=Image.new('RGB',(1280,3*306),(20,20,26)); d=ImageDraw.Draw(S)
        for i,(n,o) in enumerate(outs): S.paste(o.crop((a,0,b,138)).resize((1280,276),0),(0,i*306+28)); d.text((6,i*306+2),n,fill=(255,232,120),font=f)
        S.save(f'klm-{tag}.png')
    S=Image.new('RGB',(W,3*172),(20,20,26)); d=ImageDraw.Draw(S)
    for i,(n,o) in enumerate(outs): S.paste(o,(0,i*172+30)); d.text((6,i*172+4),n,fill=(255,232,120),font=f)
    S.save('klm-whole.png')
