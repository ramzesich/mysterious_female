"""python strip.py <folder of frames> <out.png>: the frames in a row, numbered, enlarged."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
fs=sorted(Path(sys.argv[1]).glob('*.png'),key=lambda p:int(p.stem)); F=ImageFont.truetype("arialbd.ttf",18); s,c=4,6; w,h=70*s,74*s
o=Image.new('RGB',(c*(w+4),-(-len(fs)//c)*(h+4))); d=ImageDraw.Draw(o)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB').crop((15,14,85,88)).resize((w,h),0); x,y=i%c*(w+4),i//c*(h+4); o.paste(im,(x,y)); d.text((x+4,y+2),f.stem,'black',F)
o.save(sys.argv[2])
