from PIL import Image, ImageDraw, ImageFont
R='assets/source/people/barwaitress-raw/clips/'
f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',14); Z,W,H=3,48,66
s=Image.new('RGB',(16*40*Z,6*(H*Z+16)),(74,44,34)); d=ImageDraw.Draw(s)
for r,n in enumerate(('walk-mugs','walk','blow-mugs','blow','kick-mugs','kick')):
    for k in range(16):
        try: i=Image.open(f'{R}{n}/{k}.png')
        except FileNotFoundError: continue
        c=i.crop((34,22,34+W,22+H)).resize((W*Z,H*Z),0); s.paste(c,(k*40*Z,r*(H*Z+16)+16),c); d.text((k*40*Z+3,r*(H*Z+16)),n if k==0 else str(k),font=f,fill='white')
s.save('docs/part-11-round-3/deck11/wt-clean.png')
