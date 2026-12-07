"""Every frame of the clips on strips, enlarged 2x on green, the floor's row ruled: docs/part-11-round-3/deck7/pt4-strips.png"""
from pathlib import Path
from PIL import Image, ImageDraw
H=Path(__file__).resolve().parent; O=H.parents[3]/"docs/part-11-round-3/deck7"
import sys
rows=[]
for n in sys.argv[1:]:
    ps=sorted((H/"clips"/n).glob("*.png"),key=lambda p:int(p.stem)); ims=[Image.open(p).convert("RGBA") for p in ps]
    print(n,[ (i.getbbox()) for i in ims])
    for k in range(0,len(ims),9):
        s=ims[k:k+9]; w,h=s[0].size
        o=Image.new("RGB",(9*96,h),(90,150,90))
        for j,i in enumerate(s): o.paste(i,(j*96+(96-w)//2,0),i)
        ImageDraw.Draw(o).line([(0,{80:72,96:92,64:63}[h]),(o.width,{80:72,96:92,64:63}[h])],fill=(255,255,0)); rows.append(o)
W=Image.new("RGB",(864,sum(r.height for r in rows))); y=0
for r in rows: W.paste(r,(0,y)); y+=r.height
W.resize((W.width*2,W.height*2),0).save(O/"pt4-strips.png")
