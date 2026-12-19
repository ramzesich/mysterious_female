import sys
sys.path.insert(0,'C:/Users/ramze/Development/mysterious_female-fill-ship/tools')
import playtest as pt, walk
from playtest import *
from PIL import Image, ImageDraw, ImageFont
S='window.__ship'; b=pt.Browser(stepped=True); A=[]; F=ImageFont.truetype('arialbd.ttf',20)
def snap(t): A.append((t,walk.snap(b).convert('RGB')))
try:
    b.open('?reset&play&at=gangway&cards=all',start=None); wait(.5)
    for d,l in((7,'12BR'),(9,'12BS')):
        y=floor_y(d); b.teleport(exact_x(75.3),y); wait(.8); 
        b.key('left',True); wait(.5); b.tap('e'); wait(.35)
        b.key('left',False); snap(f'{l}: deck {d}, coming in at the glass door'); b.hold('left',.6 if d==7 else .9); wait(.4); snap(f'{l}: deck {d}, past it, the lamp lit')
        print(d,her(b)['m'],b.eval(f"{S}.save.checkpoint"))
    print(b.errors[:2])
finally: b.close()
o=Image.new('RGB',(1930,2*500),'white'); D=ImageDraw.Draw(o)
for i,(t,im) in enumerate(A): x,y=i%2*970,i//2*500; D.text((x+4,y+3),t,'black',F); o.paste(im.resize((960,540),0).crop((0,60,960,530)),(x,y+28))
o.save('C:/Users/ramze/Development/mysterious_female-fill-ship/docs/part-11-round-3/deck12/bow-lamps.png')
