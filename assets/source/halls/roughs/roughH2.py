from roughH1 import *
KIND={'forward':'grey','midship':'amber','aft':'blue'}; OFF={'forward':0,'midship':100,'aft':200}
def pics(d,deck,core,xs,y,w,hh):
    for k,x in enumerate(xs):
        if k==0 and deck in (8,9,10): directory(d)
        elif x is not None: art(d,x,y,w,hh,KIND[core],deck*10+k+OFF[core])
def lamp(d,cx,y=HT-84):
    d.rectangle((cx-1,y,cx+1,y+23),fill=h('#b08a2e')); d.rectangle((cx-3,y+3,cx+2,y+19),fill=h('#f7e3b0')); d.line((cx+2,y+3,cx+2,y+19),fill=h('#d8bd7e')); d.line((cx-3,y+3,cx-3,y+19),fill=(255,250,230))
def wood(d,x0,x1,y0,y1):
    r=random.Random(4)
    for x in range(x0,x1): d.line((x,y0,x,y1-1),fill=mix(MAHO,r.choice([MAHO_L,MAHO_D,MAHO]),.3))
def champ_post(d,x):
    d.rectangle((x,6,x+6,HT-1),fill=CHAMP); d.line((x,6,x,HT-1),fill=CHAMP_L); d.line((x+6,6,x+6,HT-1),fill=CHAMP_D)
# HD: HA's stairs, HC's lift
def HD(deck,core):
    im=H1(deck,core); d=ImageDraw.Draw(im)
    marble(d,248,384,9,HT-6,6); base(d,248,384,h('#8f887c')); lift(d,288,'ch'); cove(d,0,384); return im
# HE: mahogany below the handrail and between the panels (its lamps on it), taupe cloth with the pictures above, marble at the lift in a mahogany surround
def HE(deck,core):
    im=Image.new('RGB',(W,HT),MAHO); d=ImageDraw.Draw(im); wood(d,0,248,9,HT)
    for x in PAN: cloth(d,x,x+36,12,HT-38,h('#b79c82'))
    for x in PAN:
        d.rectangle((x,HT-29,x+35,HT-11),outline=MAHO_D); d.line((x+1,HT-28,x+35,HT-28),fill=MAHO_L); d.line((x+1,HT-28,x+1,HT-11),fill=MAHO_L)
    d.line((0,HT-38,247,HT-38),fill=MAHO_L)
    pics(d,deck,core,[x+4 for x in PAN],HT-84,28,30)
    for x in PAN[:-1]: lamp(d,x+41,HT-80)
    rail(d,0,247,HT-36); base(d,0,248)
    marble(d,248,384,9,HT-6,6); base(d,248,384,h('#8f887c')); champ_post(d,242); lift(d,288,'ch'); cove(d,0,384); return im
# HF: HC's wood at the stairs, HA's coral lift
def HF(deck,core):
    im=H3(deck,core); d=ImageDraw.Draw(im)
    coral(d,248,384,9,HT-6,3); base(d,248,384); champ_post(d,242); lift(d,288,'ch'); cove(d,0,384); return im
FONT=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18)
def lab(im,t):
    d=ImageDraw.Draw(im); w=d.textlength(t,font=FONT); d.rectangle((4,4,14+w,28),fill=(20,20,24)); d.text((9,5),t,font=FONT,fill=(255,220,90)); return im
views=[('midship',8),('forward',7),('aft',6),('forward',12)]
for name,fn in (('HD',HD),('HE',HE),('HF',HF)):
    s=Image.new('RGB',(1940,680),(30,30,34))
    for k,(c,dk) in enumerate(views):
        s.paste(lab(compose(c,dk,fn).resize((960,330),0),f'{name}  {c} hall, deck {dk}'),((k%2)*970+5,(k//2)*340+5))
    s.save(H+f'r_{name}.png')
# HG: by deck: HA where the cabins are, HC on the public decks
s=Image.new('RGB',(1940,680),(30,30,34))
for k,(c,dk) in enumerate(views):
    fn=H1 if dk in (4,8,9,10) else H3
    s.paste(lab(compose(c,dk,fn).resize((960,330),0),f"HG  {c} hall, deck {dk}  ({'as HA' if fn is H1 else 'as HC'})"),((k%2)*970+5,(k//2)*340+5))
s.save(H+'r_HG.png')
