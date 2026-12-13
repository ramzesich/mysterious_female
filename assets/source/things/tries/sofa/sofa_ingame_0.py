import sys,os
sys.path.insert(0,'tools')
import playtest as pt, walk, base64
from playtest import exact_x as X, floor_y
S="window.__ship"; out=os.environ['TMP']
b=pt.Browser(stepped=True); b.open("?reset&play&at=goggles10&did=bb1", start=None); b.wait(0.6)
b.teleport(5411,floor_y(10)); b.wait(1.0)
b.eval(f"{S}.save.regions.push(6); {S}.world.refresh?.(); {S}.progress.refresh?.(); 1"); b.wait(0.5)
data=base64.b64encode(open(out+'/sofa-still.png','rb').read()).decode()
b.eval(f"""new Promise(done => {{ const s={S}; s.textures.once('addtexture-sofastill', () => {{ const i=s.add.image(5437,576,'sofastill').setOrigin(0).setDepth(5.05); s.world.add([i]); done(1); }}); s.textures.addBase64('sofastill','data:image/png;base64,{data}'); }})""",settle=True)
b.wait(0.4); f=walk.snap(b); wx,wy=b.eval(f"[{S}.cameras.main.worldView.x,{S}.cameras.main.worldView.y]"); print(wx,wy)
f.save(out+'/10ad-full.png'); dx=round(5437-wx); dy=round(576-wy)
f.crop((dx-75,dy-8,dx+225,dy+142)).resize((1200,600),0).save(out+'/10ad-sofa-art-3.png'); f.crop((dx-2,dy-6,dx+148,dy+134)).resize((1200,1120),0).save(out+'/10ad-sofa-art-close-3.png')
