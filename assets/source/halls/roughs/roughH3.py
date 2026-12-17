import roughH1 as R
from roughH1 import *
KIND={'forward':'grey','midship':'amber','aft':'blue'}; OFF={'forward':0,'midship':100,'aft':200}
def cl(d,x0,x1,y0,y1,base,top,k0):
    for y in range(y0,y1): d.line((x0,y,x1-1,y),fill=mix(base,top,k0*max(0,1-(y-y0)/34)))
    d.line((x0,y0,x0,y1-1),fill=mix(base,(255,255,255),.22)); d.line((x1-1,y0,x1-1,y1-1),fill=mix(base,(0,0,0),.25)); d.line((x0,y1-1,x1-1,y1-1),fill=mix(base,(0,0,0),.3))
def wall(deck,core,base='#b79c82',top='#f2dfbb',k0=.55,swap=False):
    im=Image.new('RGB',(W,HT),MAHO); d=ImageDraw.Draw(im); b=h(base); t=h(top)
    if not swap:
        for x in PAN: cl(d,x,x+38,9,HT-6,b,t,k0)
        coral(d,248,384,9,HT-6,3)
    else:
        for x in PAN: coral(d,x,x+38,9,HT-6,x)
        for a,z in ((248,262),(314,376)): cl(d,a,z,9,HT-6,b,t,k0)
        cl(d,262,314,9,HT-6,b,t,k0); mirror(d,376,8,9,HT-6)
    mirror(d,0,11,9,HT-6)
    for x in PAN: mirror(d,x+38,8,9,HT-6)
    for k,x in enumerate(PAN):
        if k==0 and deck in (8,9,10): directory(d)
        else: art(d,x+5,HT-84,28,30,KIND[core],deck*10+k+OFF[core])
    rail(d,0,241,HT-34); base_(d,0,241)
    d.rectangle((241,6,247,HT-1),fill=CHAMP); d.line((241,6,241,HT-1),fill=CHAMP_L); d.line((247,6,247,HT-1),fill=CHAMP_D)
    base_(d,248,384); lift(d,288,'ch'); cove(d,0,384); return im
base_=R.base
def flight2(deck):
    """Open steps as on the ship: thick dark treads, the dark between them, a cream side outlined dark, its shadow on the wall."""
    if deck==12: return None
    sh=Image.new('RGBA',(W,HT)); b=Image.new('RGBA',(W,HT)); D=ImageDraw.Draw(b); S=ImageDraw.Draw(sh)
    xb,xt=(64,240) if deck%2==0 else (240,64); n=18; s=1 if xt>xb else -1
    at=lambda t:(round(xb+(xt-xb)*t),round(HT-144*t))
    for i in range(1761):
        x,y=at(i/1760); S.line((x,y+4,x,min(HT-1,y+26)),fill=(30,16,20,84)); 
    for i in range(1761):
        x,y=at(i/1760); S.line((x,y+4,x,min(HT-1,y+18)),fill=(30,16,20,120))
    for i in range(n):                                   # the steps, dark between
        x0,y0=at(i/n); x1,y1=at((i+1)/n); a,c=min(x0,x1),max(x0,x1)
        D.rectangle((a,y1,c-1,y0+3),fill=h('#2a2230')+(255,))
    for i in range(1761):                                # the side: a cream band between dark lines
        x,y=at(i/1760); D.line((x,y+4,x,y+10),fill=h('#f1e9d2')+(255,)); D.point((x,y+3),fill=h('#4a3a34')+(255,)); D.point((x,y+10),fill=h('#bcae8c')+(255,)); D.point((x,y+11),fill=h('#3a2a28')+(255,))
    for i in range(n):
        x0,y0=at(i/n); x1,y1=at((i+1)/n); a,c=min(x0,x1),max(x0,x1)
        D.rectangle((a-(s>0),y1,c-1+(s<0),y1+3),fill=h('#1d2340')+(255,)); D.line((a-(s>0),y1,c-1+(s<0),y1),fill=h('#5277b8')+(255,))
    sh.alpha_composite(b); return sh,flight(deck)[1]
def comp(core,deck,wkw,fl):
    w=Image.open(H+f'w_{core}_{deck}.png').convert('RGBA'); f=Image.open(H+f'f_{core}_{deck}.png').convert('RGBA')
    hall=wall(deck,core,**wkw).convert('RGBA')
    for p in (fl(deck) or ()): hall.alpha_composite(p)
    out=w.copy(); out.paste(hall.crop((5,0,379,128)),(53,67)); f.paste((0,0,0,0),(0,0,480,67)); f.paste((0,0,0,0),(0,203,480,270)); out.alpha_composite(f)
    return out.convert('RGB').crop((0,50,480,215))
DARK=dict(base='#8b6c57',top='#c9a583',k0=.6); MID=dict(base='#a08068',top='#dcbd98',k0=.5)
OPT=[('HA',{},flight,'as it was'),('HA1',DARK,flight,'darker cloth, same stairs'),('HA2',{},flight2,'same cloth; open dark steps, outlined side, shadow'),('HA3',MID,flight2,'a little darker cloth + the stairs of HA2'),('HA4',dict(swap=True),flight2,'coral behind the stairs, taupe at the lift')]
lum=lambda c:sum(k*((v/255)/12.92 if v/255<=.03928 else ((v/255+.055)/1.055)**2.4) for k,v in zip((.2126,.7152,.0722),c))
if __name__=='__main__':
    F=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18)
    s=Image.new('RGB',(1940,5*340),(30,30,34))
    for r,(n,kw,fl,t) in enumerate(OPT):
        for c,(core,dk) in enumerate((('midship',8),('forward',7))):
            im=comp(core,dk,kw,fl).resize((960,330),0); d=ImageDraw.Draw(im); tx=f'{n}  {t}' if c==0 else f'{n}  forward, deck 7'; w=d.textlength(tx,font=F); d.rectangle((4,4,14+w,28),fill=(20,20,24)); d.text((9,5),tx,font=F,fill=(255,220,90)); s.paste(im,(c*970+5,r*340+5))
        hall=wall(6,'aft',**kw).convert('RGB'); side=h('#e8dfc6') if fl is flight else h('#f1e9d2')
        # the wall round the flight: above and below its side, on the panels
        W0=[hall.getpixel((x,y)) for x in range(70,200) for y in (int(HT-144*(x-64)/176)-12,int(HT-144*(x-64)/176)+30) if 12<y<HT-8]
        m=sorted(lum(p) for p in W0)[len(W0)//2]; L=lum(side); print(n,'side against wall %.2f : 1'%((L+.05)/(m+.05)),'step against wall %.2f'%((m+.05)/(lum(h('#27304f' if fl is flight else '#1d2340'))+.05)))
    s.save(H+'r_HA1-4.png')
