import sys, os, base64
from PIL import Image, ImageDraw, ImageFont
R="C:/Users/ramze/Development/mysterious_female-fill-ship"; sys.path.insert(0,R+"/tools"); sys.path.insert(0,R+"/docs/part-11-round-3/deck12")
import playtest as pt, walk
S="window.__ship"; D=R+"/assets/source/things/tries/bouquet-vase/"; F=ImageFont.truetype("arialbd.ttf",26)
b=pt.Browser(stepped=True); shots=[]
try:
    b.open("?reset&play&at=cabin&did=catch,home,bouquet&cards=all",start=None); pt.wait(1.2)
    print(b.eval(f"JSON.stringify({S}.world.things.filter(t=>t.route==='cabin').map(t=>[t.id,t.x,t.y,t.items?.map(i=>[i.x,i.y,i.depth,i.frame?.name,i.displayHeight])]))"), b.eval(f"JSON.stringify({S}.world.data.finale?.home ?? null)"))
    for n in ("12W","12X","12Y"):
        u="data:image/png;base64,"+base64.b64encode(open(D+n+".png","rb").read()).decode()
        b.eval(f"new Promise(r => {{ {S}.textures.once('addtexture', () => r(1)); {S}.textures.addBase64('mock-{n}', '{u}'); }})"); pt.wait(.2)
        b.eval(f"(() => {{ const w={S}.world; window.__v?.destroy(); const im={S}.add.image(2603, 992-40, 'mock-{n}').setOrigin(.5,1); w.add([im]); im.setDepth(w.depthFor('cabin')+0.0000001); window.__v=im; return 1; }})()"); pt.wait(.2)
        print(b.eval(f"JSON.stringify({S}.worldLayer.list.filter(i=>i.visible && Math.abs(i.x-2616)<14 && Math.abs(i.y-950)<14).map(i=>[i.texture?.key,i.x,i.y,i.depth]))"), b.eval("window.__v.depth"))
        im=walk.snap(b).convert("RGB"); im.save(os.environ["TMP"]+f"/vase-{n}.png"); shots.append(im)
    print(b.errors[:3])
finally: b.close()
W=Image.new("RGB",(3*490-10,3*0+40+520),"white"); d=ImageDraw.Draw(W)
for k,(im,t) in enumerate(zip(shots,("12W  clear glass","12X  white porcelain, pink bow","12Y  teal ceramic"))):
    d.text((k*490+6,6),t,fill="black",font=F); W.paste(im.crop((263,88,343,173)).resize((480,510),0),(k*490,40))
F2=shots[2]; F2.resize((F2.width*3,F2.height*3),0).save(R+"/docs/part-11-round-3/deck12/vase-cabin.png")
W.save(R+"/docs/part-11-round-3/deck12/vase-looks.png")
