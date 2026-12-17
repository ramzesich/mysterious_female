from roughH1 import *
S=Image.new('RGB',(144,88),h('#3a3436')); d=ImageDraw.Draw(S)
def top(x):
    d.rectangle((x,7,x+35,9),fill=h('#fff3cf')); d.line((x,10,x+35,10),fill=h('#b8a078'))
def foot(x):
    d.rectangle((x,75,x+35,80),fill=CHAMP); d.line((x,75,x+35,75),fill=CHAMP_L); d.line((x,80,x+35,80),fill=CHAMP_D)
def rl(x):
    d.line((x,50,x+35,50),fill=h('#f0d58c')); d.line((x,51,x+35,51),fill=h('#a87c2c'))
    for i in (5,30): d.rectangle((x+i,52,x+i+1,53),fill=h('#a87c2c'))
# LA coral veneer below, smoked mirror above
x=8; d.rectangle((x,11,x+35,80),fill=h('#b9512f')); d.rectangle((x+3,13,x+32,45),fill=h('#6d7080')); d.rectangle((x+3,13,x+32,13),fill=CHAMP_L); d.rectangle((x+3,45,x+32,45),fill=CHAMP_D); d.line((x+3,13,x+3,45),fill=CHAMP); d.line((x+32,13,x+32,45),fill=CHAMP)
for k in range(12): d.point((x+9+k//2,38-2*k),fill=h('#a9b0bd')); d.point((x+10+k//2,38-2*k),fill=h('#a9b0bd'))
d.line((x+17,54,x+17,75),fill=h('#8f3a20')); d.line((x+18,54,x+18,75),fill=h('#cc6a44')); rl(x); top(x); foot(x)
# LB brushed champagne metal in three tall panels
x=54
for k in range(3):
    a=x+k*12; 
    for i in range(12): d.line((a+i,11,a+i,75),fill=mix(h('#a48c68'),h('#dcc9a0'),1-abs(i-5)/6))
    d.line((a,11,a,75),fill=h('#6f5a3c'))
rl(x); top(x); foot(x)
# LC burl wood in a cream frame, as the atrium's columns
x=100; d.rectangle((x,11,x+35,80),fill=h('#e6dec8')); r=random.Random(2)
for (y0,y1) in ((14,46),(55,73)):
    d.rectangle((x+3,y0,x+32,y1),fill=h('#a55a2a'))
    for _ in range(70):
        px,py=r.randrange(x+4,x+31),r.randrange(y0+1,y1); d.line((px,py,px+r.choice((1,2)),py),fill=h(r.choice(('#8a4420','#c27a3e','#b56a34'))))
    d.rectangle((x+3,y0,x+32,y1),outline=h('#b8934a'))
rl(x); top(x); foot(x)
S.save('in_cars.png'); S.resize((1152,704),0).save('in_cars_big.png')
