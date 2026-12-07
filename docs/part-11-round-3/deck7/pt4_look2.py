import json
from PIL import Image
from pathlib import Path
R=Path(__file__).resolve().parents[3]/"assets/sprites"
def sheet(f,c,cols=None):
    d=json.load(open(R/f"{f}.json")); im=Image.open(R/f"{f}.png").convert("RGBA"); cols=cols or d.get("cols") or im.width//c
    return lambda k:[im.crop((i%cols*c,i//cols*c,i%cols*c+c,i//cols*c+c)) for i in (d.get("anims") or d["clips"])[k]]
h=sheet("her",84,48); m=sheet("her-mishaps",112,48); 
d=json.load(open(R/"gags.json")); print(type((d.get('anims') or d.get('clips'))['jog-bowled']))
g=sheet("gags",128)
rows=[h("slipfall"),h("tripfall"),h("stumble"),h("dazed-sit"),h("dazed-lie"),h("reel"),m("cart-bounce"),g("jog-bowled"),g("jog-shoved")]
W=max(sum(i.width for i in r) for r in rows); H=sum(r[0].height for r in rows)
o=Image.new("RGB",(W,H),(90,150,90)); y=0
for r in rows:
    x=0
    for i in r: o.paste(i,(x,y),i); x+=i.width
    y+=r[0].height
o.save(Path(__file__).parent/"pt4-look2.png"); print(o.size)
