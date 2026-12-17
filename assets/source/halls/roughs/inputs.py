import roughH3 as R3
from roughH3 import *
G=(40,190,90); KW=MID
def bare():
    im=Image.new('RGB',(W,HT),MAHO); d=ImageDraw.Draw(im); b=h(KW['base']); t=h(KW['top'])
    for x in PAN: cl(d,x,x+38,9,HT-6,b,t,KW['k0'])
    coral(d,248,384,9,HT-6,3); mirror(d,0,11,9,HT-6)
    for x in PAN: mirror(d,x+38,8,9,HT-6)
    rail(d,0,241,HT-34)
    for x in PAN: d.rectangle((x+18,HT-32,x+19,HT-30),fill=h('#d9a43b'))
    base_(d,0,241); d.rectangle((241,6,247,HT-1),fill=CHAMP); d.line((241,6,241,HT-1),fill=CHAMP_L); d.line((247,6,247,HT-1),fill=CHAMP_D)
    base_(d,248,384); lift(d,288,'ch'); r=random.Random(8)
    for y in range(HT-51,HT-41):
        for x in range(256,266): d.point((x,y),fill=h('#b9512f'))
    cove(d,0,384); return im
im=bare(); im.crop((0,0,256,128)).save('in2_wall.png'); im.crop((240,0,384,128)).save('in2_lift.png')
b=Image.new('RGB',(208,184),G); D=ImageDraw.Draw(b); X,Y=16,172; n=18
at=lambda t:(X+round(176*t),Y-round(144*t))
for i in range(n):
    x0,y0=at(i/n); x1,y1=at((i+1)/n); D.rectangle((x0,y1,x1-1,y0+3),fill=h('#2a2230'))
for i in range(1761):
    x,y=at(i/1760); D.line((x,y+4,x,y+10),fill=h('#f1e9d2')); D.point((x,y+3),fill=h('#4a3a34')); D.point((x,y+10),fill=h('#bcae8c')); D.point((x,y+11),fill=h('#3a2a28'))
for i in range(n):
    x0,y0=at(i/n); x1,y1=at((i+1)/n); D.rectangle((x0-1,y1,x1-1,y1+3),fill=h('#1d2340')); D.line((x0-1,y1,x1-1,y1),fill=h('#5277b8'))
for i in range(0,n+1,3):
    x,y=at(i/n); D.line((x,y-21,x,y),fill=h('#e0b04a')); D.line((x+1,y-21,x+1,y),fill=h('#8f6a24'))
for o,c in ((-23,'#f0a866'),(-22,'#cd683d'),(-21,'#8e4426')):
    for i in range(1761): x,y=at(i/1760); D.point((x,y+o),fill=h(c))
b.save('in2_flight.png')
def pic(d,x,y,w,hh,fr,pal,seed):
    r=random.Random(seed); P=[h(c) for c in pal]; px=d._image.load()
    d.rectangle((x,y,x+w-1,y+hh-1),fill=h(fr)); d.line((x,y,x+w-1,y),fill=mix(h(fr),(255,255,255),.35)); d.line((x,y+hh-1,x+w-1,y+hh-1),fill=mix(h(fr),(0,0,0),.35))
    a,b_,c=r.uniform(.06,.16),r.uniform(.05,.13),r.uniform(0,6); a2,b2=r.uniform(-.2,.2),r.uniform(.08,.2)
    for j in range(y+2,y+hh-2):
        for i in range(x+2,x+w-2):
            u,v=i-x,j-y; q=math.sin(a*u*1.6+b_*v+c)+math.sin(a2*u+b2*v+c*2)
            px[i,j]=P[0] if q<-.8 else P[1] if q<.5 else P[2] if q<1.4 else P[3]
SETS={'forward':(('#d8cbb0',('#4e8288','#ddd0b4','#ece2cb','#c98a52')),('#3c3434',('#3d6670','#8fb0ae','#dcd3bc','#c98a52')),('#d8cbb0',('#c27f4a','#e6d8bb','#ddd0b4','#4e8288'))),
 'midship':(('#b9ae98',('#6f8a7e','#a9b8a6','#d7d5c0','#e8e2cf')),('#4a4038',('#556b80','#8ba0ad','#c3ccc9','#e5e0d0')),('#b9ae98',('#8a5a48','#bd8d72','#dcc3a6','#efe3cc'))),
 'aft':(('#a59a88',('#4b494e','#716e6f','#9a958d','#c9c3a8')),('#8f8675',('#403c3c','#8c7c62','#d3a851','#ecdfc4')),('#cfc3a8',('#7b4f2c','#a9763f','#cfa067','#e6cfa4')))}
def slots():
    out=[]; y=3
    for kind,hh,w,rows in ((0,30,28,2),(1,50,26,2),(2,30,28,2)):
        for _ in range(rows):
            for i in range(8): out.append((kind,2+i*32+(28-w)//2,y,w,hh))
            y+=hh+3
    return out
if __name__=='__main__':
    for core,S3 in SETS.items():
        s=Image.new('RGB',(256,244),h('#a08068')); d=ImageDraw.Draw(s)
        for k,(kind,x,y,w,hh) in enumerate(slots()): pic(d,x,y,w,hh,*S3[kind],700+k*3+OFF[core])
        s.save(f'in2_art_{core}.png')
    S=Image.new('RGB',(1048,1640),(90,90,90))
    for n_,x,y in (('wall',0,0),('lift',520,0),('flight',0,270),('art_forward',520,270),('art_midship',0,730),('art_aft',520,730)):
        i=Image.open(f'in2_{n_}.png'); S.paste(i.resize((i.width*2,i.height*2),0),(x,y))
    S.crop((0,0,1048,1230)).save('ins2.png')
