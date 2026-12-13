import sys,os,json,base64
sys.path.insert(0,'tools')
import playtest as pt, walk
from playtest import floor_y
from PIL import Image,ImageDraw
S="window.__ship"; out=os.environ['TMP']; q=json.load(open(out+'/sofa-seq.json')); pre=sys.argv[1]
b=pt.Browser(stepped=True); b.open("?reset&play&at=goggles10&did=bb1", start=None); b.wait(0.6)
b.teleport(5411,floor_y(10)); b.wait(1.0)
b.eval(f"{S}.save.regions.push(6); {S}.world.refresh?.(); {S}.progress.refresh?.(); 1"); b.wait(0.5)
data=base64.b64encode(open(out+'/sofa-seq.png','rb').read()).decode()
b.eval(f"""new Promise(done => {{ const s={S}; s.textures.once('addtexture-sofaseq', () => {{ const tx=s.textures.get('sofaseq'); for (let k=0;k<{q['n']};k++) tx.add('f'+k,0,k%{q['w']}*160,Math.floor(k/{q['w']})*136,160,136); const i=window.__sofa=s.add.image(5437,576,'sofaseq','f0').setOrigin(0).setDepth(5.05); s.world.add([i]); done(1); }}); s.textures.addBase64('sofaseq','data:image/png;base64,{data}'); }})""",settle=True)
b.wait(0.3); fr=[]
for k in range(q['n']):
    b.eval(f"window.__sofa.setFrame('f{k}'); 1"); f=walk.snap(b); fr.append(f); b.wait(0.083)
wx,wy=b.eval(f"[{S}.cameras.main.worldView.x,{S}.cameras.main.worldView.y]"); dx=round(5437-wx); dy=round(576-wy)
box=(dx-60,dy-8,dx+170,dy+142); big=[f.crop(box).resize((920,600),0) for f in fr]; big[0].save(f'{out}/{pre}.gif',save_all=True,append_images=big[1:],duration=q['ms'],loop=0)
bx=(dx-2,dy-4,dx+146,dy+132); z=2; w,h=148*z,136*z; k=list(range(0,q['n'],2)); s=Image.new('RGB',(6*w,((len(k)+5)//6)*(h+12)),'white'); d=ImageDraw.Draw(s)
for i,j in enumerate(k): x,y=i%6*w,i//6*(h+12); s.paste(fr[j].crop(bx).resize((w,h),0),(x,y+12)); d.text((x+2,y),f'{j*q["ms"]} ms',fill='black')
s.save(f'{out}/{pre}.png'); print(s.size)

Z=6; cl=(dx-2,dy-4,dx+146,dy+132); ks=[0,4,22,36,45,55]; o=Image.new('RGB',(3*148*4,2*136*4+8),'white')
for i,j in enumerate(ks): o.paste(fr[j].crop(cl).resize((592,544),0),(i%3*592,i//3*548))
o.save(f'{out}/{pre}-close.png')
