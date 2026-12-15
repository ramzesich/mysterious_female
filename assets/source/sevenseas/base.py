import os,math,random,numpy as np
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H=2336,128
BAY=Image.open('bay-s3.png').convert('RGBA'); B=np.array(BAY)
def wall():
    out=np.zeros((H,W,4),np.uint8)
    def tile(a,b): return list(range(a,b))+list(range(b-1,a-1,-1))
    cloth=tile(38,62)+tile(193,217)
    for x in range(W):
        out[13:92,x]=B[13:92,cloth[x%len(cloth)]]
        out[91:,x]=B[91:,36+(x%144)]
        out[:13,x]=B[:13,30+(x%44)]
    return Image.fromarray(out)
def column():
    c=BAY.crop((8,11,36,H)); a=np.array(c); w=B  # the wall and stone beside it cut off by its outline, row by row
    for j in range(a.shape[0]):
        y=j+11
        x0,x1=(2,26) if y<19 else (3,25) if y<20 else (5,23) if y<107 else (4,24) if y<111 else (2,26)
        a[j,:x0]=0; a[j,x1:]=0
    return Image.fromarray(a)
COL=column()
def glassR(w,h,sky=.34,S=4):
    blues=[(22,78,118),(36,104,150),(62,140,190),(96,172,216),(150,206,236),(218,240,250)]
    n=4
    def crest(k,x):
        u=x/w; base=[sky,.5,.68,.86][k]
        return h*(base+[(.06*math.sin(2.6*u+3.4)+.05*u*-1+.02),(.07*math.sin(3.4*u+.6)),(.09*math.sin(3.1*u+2.2)),(.06*math.sin(4.2*u+.2))][k])
    im=np.zeros((h*S,w*S,3),float)
    for X in range(w*S):
        x=(X+.5)/S; cs=[crest(k,x) for k in range(n)]+[h*1.2]
        for Y in range(h*S):
            y=(Y+.5)/S
            if y<cs[0]:
                t=abs((x%22)-11)/11; im[Y,X]=[a+(b-a)*(1-t)**1.5 for a,b in zip((240,172,118),(255,222,180))]; continue
            k=max(i for i in range(n) if y>=cs[i]); d=y-cs[k]; hh=[26,28,30,30][k]; t=min(1.6,d/hh)
            A=[34,44,52,40][k]; dr=[1,1,1,1][k]; u=x+dr*A*math.sqrt(t)+17*k; sw=[7,9,11,12][k]; q=math.floor(u/sw); f=(u/sw-q)
            r=random.Random(q*37+k*101); c=blues[min(5,max(0,round([.9,1.9,2.9,3.6][k]+r.choice((-1.4,-.6,0,.7,1.5)))))]
            if d<.9 or f<.1: c=(18,56,88)
            im[Y,X]=c
    return Image.fromarray(im.reshape(h,S,w,S,3).mean((1,3)).round().astype(np.uint8)).convert('RGBA')
WH,WHD,WHDD=(242,238,228),(214,206,192),(150,136,120)
def mould(im,a,y0,b,y1):
    d=ImageDraw.Draw(im); l=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(l).rectangle((a+3,y0+3,b-3,y1-3),fill=(236,220,200,70)); im.alpha_composite(l); d=ImageDraw.Draw(im)
    d.rectangle((a,y0,b,y1),outline=WH); d.rectangle((a+1,y0+1,b-1,y1-1),outline=WHD); d.rectangle((a+2,y0+2,b-2,y1-2),outline=WHDD); d.line((a,y1+1,b,y1+1),fill=WHDD)
def panelrough(im,cx,w=178,y0=15,y1=103):
    d=ImageDraw.Draw(im); a=cx-w//2
    d.rectangle((a-7,y0-2,a+w+6,y1+6),fill=WHDD); d.rectangle((a-7,y0-2,a+w+6,y1+5),fill=WHD); d.rectangle((a-6,y0-2,a+w+5,y1+4),fill=WH); d.rectangle((a-3,y0-1,a+w+2,y1+2),fill=WHD); d.rectangle((a-1,y0-1,a+w,y1+1),fill=(26,28,38))
    im.paste(glassR(w,y1-y0+1),(a,y0)); d=ImageDraw.Draw(im)
    for i in range(1,6): x=a+w*i//6; d.line((x,y0,x,y1),fill=(26,28,38))
    for i in range(1,4): y=y0+(y1-y0)*i//4; d.line((a,y,a+w-1,y),fill=(26,28,38))
def menucase(im,cx,y=46):
    d=ImageDraw.Draw(im); GOD,GO,GOL=(150,102,48),(214,164,82),(250,220,144)
    d.rectangle((cx-18,y,cx+18,y+27),fill=GOD); d.rectangle((cx-18,y,cx+17,y+26),fill=GO); d.rectangle((cx-15,y+3,cx+15,y+24),fill=(112,104,96)); d.line((cx-15,y+3,cx+15,y+3),fill=GOL); d.line((cx-12,y+4,cx+12,y+4),fill=(255,240,200))
    for i in (-11,-4,3,10): d.rectangle((cx+i-2,y+8,cx+i+3,y+21),fill=WH); [d.line((cx+i-1,yy,cx+i+2,yy),fill=(170,164,156)) for yy in range(y+10,y+20,2)]
if __name__=='__main__':
    im=wall(); panelrough(im,1352)
    for c in (212,1240,1464): im.alpha_composite(COL,(c-14,11))
    mould(im,14,18,200,86); menucase(im,152,42)
    im.crop((1224,0,1480,H)).convert('RGB').save('in_glass.png'); im.crop((0,0,256,H)).convert('RGB').save('in_panel.png')
    Z=Image.new('RGB',(1024,1032)); Z.paste(Image.open('in_glass.png').resize((1024,512),0),(0,0)); Z.paste(Image.open('in_panel.png').resize((1024,512),0),(0,520)); Z.save('ins.png')
