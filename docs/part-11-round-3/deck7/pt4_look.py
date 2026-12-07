from PIL import Image
from pathlib import Path
R=Path(__file__).resolve().parents[3]; F=R/"assets/source/people/fitter"
ims=[Image.open(F/f"{n}.png").convert("RGBA") for n in ("stand","front","back")]+[Image.open(p).convert("RGBA") for p in sorted((F/"work").glob("*.png"))]
print([i.size for i in ims],[i.getbbox() for i in ims])
w=sum(i.width for i in ims); h=max(i.height for i in ims)
o=Image.new("RGBA",(w,h),(90,150,90,255)); x=0
for i in ims: o.paste(i,(x,h-i.height),i); x+=i.width
o=o.resize((o.width*3,o.height*3),0)
sp=Image.open(Path(__file__).parent/"pt4-spot-90.png").resize((480,270),0).crop((120,130,300,190)).resize((1080,360),0)
out=Image.new("RGB",(max(o.width,1080),o.height+370)); out.paste(o,(0,0)); out.paste(sp,(0,o.height+10)); out.save(Path(__file__).parent/"pt4-look.png")
s=Image.open(Path(__file__).parent/"pt4-spot-90.png").resize((480,270),0)
for y in range(160,182): print(y,[ "%02x%02x%02x"%s.getpixel((x,y))[:3] for x in (300,301,302,303,304,305,306,307,308)])
