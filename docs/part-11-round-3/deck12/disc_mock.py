"""54's look: the longer lane, the lady's cue and push, the disc, in the running game (a mock-up drawn into the page; nothing built)."""
import sys, os, base64
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parents[2]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; F = ImageFont.truetype("arialbd.ttf", 26); X = pt.exact_x; b = pt.Browser(stepped=True); out = []
uri = lambda f: "data:image/png;base64," + base64.b64encode((R / f).read_bytes()).decode()
try:
    b.open("?play&at=wedding12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(1); b.eval(f"{S}.scareContact=()=>false; 1")
    sheet = Image.open(R / "assets/ship/shuffle.png")
    for k in (0, 2, 5): sheet.crop((112 * k, 0, 112 * k + 112, 96)).save(Path(os.environ["TMP"]) / f"sl{k}.png")
    for n, u in [(f"sl{k}", "data:image/png;base64," + base64.b64encode((Path(os.environ["TMP"]) / f"sl{k}.png").read_bytes()).decode()) for k in (0, 2, 5)] + [("sdisc", uri("assets/ship/shuffle-disc.png"))]:
        b.eval(f"new Promise(r => {{ {S}.textures.once('addtexture', () => r(1)); {S}.textures.addBase64('{n}', '{u}'); }})"); pt.wait(.1)
    b.teleport(X(158.2), pt.D12); pt.wait(.8)
    b.eval(f"""(() => {{ const s={S}, L=s.worldLayer.list, near=(n,x)=>L.filter(i=>i.frame?.name?.startsWith?.(n) && Math.abs(i.x-x)<30);
      const mv=(n,a,c)=>near(n,a).forEach(i=>i.x+=c-a); L.filter(i=>i.frame?.name?.startsWith?.('shuffle-disc')).forEach(i=>i.setVisible(false));
      mv('cue-rack',{X(159.8)},{X(161.0)}); mv('golf-bag',{X(160.9)},{X(163.65)});
      const P=s.world.people.byId, a=P.amb_shuffle_a, c=P.amb_shuffle_b; c.sprite.setAlpha(0); c.items?.forEach(i=>i.setAlpha?.(0)); a.sprite.anims.stop();
      const g=s.add.graphics().setDepth(a.sprite.depth-0.2); g.fillStyle(0x4d9be6,1).fillRect({X(155.6)},414,{X(160.5)-X(155.6)},2); for(let x={X(155.6)}+20;x<{X(160.5)}-20;x+=22) g.fillStyle(0xffffff,1).fillRect(x,414,1,2); for(const x of [{X(155.6)}+2,{X(160.5)}-4]) g.fillStyle(0xf9c22b,1).fillRect(x,414,2,2);
      window.__l=s.add.image({X(160.35)},416,'sl0').setDepth(a.sprite.depth).setScale(1); window.__d=s.add.image(0,416,'sdisc').setOrigin(.5,1).setDepth(a.sprite.depth+0.01); s.world.add([g,window.__l,window.__d]); window.__a=a; return 1; }})()""")
    push = b.eval(f"{S}.cache.json.get('people-meta')?.people?.shuffle_a?.anims?.push ?? null"); print("push", push, b.eval("window.__a.sprite.frame.name"))
    f0 = int(b.eval("window.__a.meta.stand"))
    def pose(man, lady, disc, her, t):
        b.teleport(X(her), pt.D12); pt.wait(.3)
        b.eval(f"(() => {{ const a=window.__a, l=window.__l; a.sprite.anims.stop(); a.sprite.setFrame({f0 + 3 + man}); l.setTexture('sl{lady}').setFlipX(true).setOrigin({(112 - 44) / 112},{90 / 96}).setPosition({X(160.35)},416); window.__d.x={disc}; return 1; }})()")
        out.append((t, walk.snap(b).convert("RGB")))
    A, B = X(156.04), X(160.35)
    pose(0, 0, A + 34, 158.2, "1  He takes aim, she waits: the lane is safe"); pose(5, 0, A + 70, 157.2, "2  He pushes: the disc slides at her"); pose(0, 5, B - 63 - 12, 158.2, "3  The lady pushes it back")
    print(b.errors[:2])
finally: b.close()
W = Image.new("RGB", (960, 3 * 460), "white"); d = ImageDraw.Draw(W)
for k, (t, im) in enumerate(out): d.text((6, k * 460 + 4), t, fill="black", font=F); W.paste(im.crop((0, 55, 480, 265)).resize((960, 420), 0), (0, k * 460 + 36))
W.save(HERE / "disc-mock.png")
