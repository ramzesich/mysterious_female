import colorsys
from PIL import Image,ImageDraw,ImageFont,ImageOps
R="C:/Users/ramze/Development/mysterious_female-refine/assets/source/people/extravagant-raw/clean/"
def lady(n):
    im=Image.open(R+n+"/0.png").convert("RGBA"); p=im.load()
    for y in range(80):
        for x in range(80):
            r,g,b,a=p[x,y]
            if not a: continue
            teal=b>r+12 and g>r+12
            far=x>=52
            cloth=x>=(28 if n=="turban" else 34) and y>=54
            leg=y>=62 and x<(10 if n=="turban" else 8)
            rail=x<(9 if n=="turban" else 7) and y>44 and max(r,g,b)<60
            lamp=x>=37 and y>=44
            if teal or far or cloth or leg or rail or lamp: p[x,y]=(0,0,0,0)
    return im
def room(k,tx,floor,box,n,dx,cover):
    b=Image.open(k+".png").convert("RGB"); 
    if n is None: return b
    w=46; src=b.crop((tx,floor-64,tx+w,floor)); b.paste(ImageOps.mirror(src),(tx-w,floor-64))
    top=b.crop(cover)
    l=lady(n); b.paste(l,(tx-40+dx,floor-80),l)
    b.paste(top,cover[:2]); return b
F=ImageFont.truetype("arialbd.ttf",24)
rooms=[("cucina",187,178,"La Cucina"),("green",256,178,"Seven Seas, forward"),("navy",256,178,"Seven Seas, aft")]
Z=4;W,H=120,92
out=Image.new("RGB",(3*(W*Z+10)+10,3*(H*Z+44)+10),(14,14,20)); d=ImageDraw.Draw(out)
import sys
for i,(k,tx,fl,name) in enumerate(rooms):
    for j,(n,t) in enumerate([(None,"now"),("turban","the turban"),("hat","the plumed hat")]):
        cov=(tx-15,fl-25,tx+16,fl) 
        im=room(k,tx,fl,None,n,7,cov).crop((tx-60,fl-84,tx+60,fl+8)).resize((W*Z,H*Z),Image.NEAREST)
        x=10+j*(W*Z+10); y=10+i*(H*Z+44); out.paste(im,(x,y+36)); d.text((x+4,y+4),f"5Z{'ABCDEFGHI'[i*3+j]}  {name}: {t}",font=F,fill=(255,214,80))
out.save("rough-dine.png"); print(out.size)
