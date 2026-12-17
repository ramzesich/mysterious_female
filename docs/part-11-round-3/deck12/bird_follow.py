"""The birdwatcher (12AA) under the real gull in the running game, before he is built: his walk and his stop at the rail laid in as a picture, moved by
the rule the build will use. He walks after the gull; at his stretch's end he stands at the rail, his back to us, until the gull, on its way
back, is `LEAD` px short of the middle of its round: the same time at each end."""
import base64, io, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw
RAW = R / "assets/source/people/birdwatcher-raw"
LO, HI, V, STRIDE, LEAD, FPS = exact_x(140.35), exact_x(144.65), 60, 4.55, 60, 15
S = "window.__ship"; out = Path(__file__).with_name("bird-follow")
def wash(im, k=0.12, w=(0xE9, 0xDF, 0xCC)):
    im = im.copy(); im.putdata([(*(round(c + (z - c) * k) for c, z in zip(p[:3], w)), p[3]) for p in im.get_flattened_data()]); return im
pics = {f"w{i}": Image.open(RAW / f"clean/walk/{i:02d}.png") for i in range(12)}
r = Image.new("RGBA", (72, 72), (0, 0, 0, 0)); r.alpha_composite(Image.open(RAW / "rail.png").convert("RGBA"), (4, 6)); pics["rail"] = wash(r)
b = pt.Browser(stepped=True); shots, log = [], []
try:
    b.open("?reset&play&at=sundeck&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1.5)
    b.teleport(exact_x(138.9), floor_y(12)); b.wait(1)
    b.eval(f"(c => {{ c.stopFollow(); c.centerOn({exact_x(142.4)}, {floor_y(12) - 65}); }})({S}.cameras.main)")
    for k, im in pics.items():
        f = io.BytesIO(); im.save(f, "PNG"); d = base64.b64encode(f.getvalue()).decode()
        b.eval(f"new Promise(q => {{ const t = {S}.textures; t.once('addtexture-bw-{k}', () => q(1)); t.addBase64('bw-{k}', 'data:image/png;base64,{d}'); }})", settle=True)
    b.eval(f"(s => {{ window.__bw = s.add.image(0, 0, 'bw-w0').setOrigin(0.5, 68 / 72).setDepth(s.DEPTH.player - 0.2); s.world.add([window.__bw]); }})({S})")
    x, way, state, walked = LO, 1, "rail", 0.0
    mid, g0 = walk.js(b, f"{S}.world.foodGulls.gull_pool.def.x"), None
    for n in range(FPS * 15):
        b.advance(1 / FPS - 1 / 60)      # (the snapshot itself steps a sixtieth)
        g = walk.js(b, f"{S}.world.foodGulls.gull_pool.birds[0].x")
        if state == "rail":
            if g0 is not None and (g - g0) * way > 0 and (g - mid) * way > -LEAD and (g - mid) * way < 0: state = "walk"; walked = 0.0
        else:
            x += way * V / FPS; walked += V / FPS
            if (way > 0 and x >= HI) or (way < 0 and x <= LO): x = min(HI, max(LO, x)); state = "rail"; way = -way
        g0 = g
        key = "rail" if state == "rail" else f"w{int(walked / STRIDE) % 12}"
        b.eval(f"window.__bw.setTexture('bw-{key}').setPosition({round(x)}, {floor_y(12)}).setFlipX({str(state == 'walk' and way < 0).lower()})")
        log.append((round(n / FPS, 1), state, round(x - LO), round(g - x))); shots.append(walk.snap(b))
finally:
    b.close()
last = None
for t, s, px, gap in log:
    if s != last: print(t, s, "at", px, "gull", gap); last = s
g = [i.crop((0, 20, 480, 220)).resize((960, 400), Image.NEAREST) for i in shots]
g[0].save(f"{out}.gif", save_all=True, append_images=g[1:], duration=round(1000 / FPS / 10) * 10, loop=0)
pick = shots[::len(shots) // 9][:9]
o = Image.new("RGB", (3 * 484, 3 * 164)); d = ImageDraw.Draw(o)
for i, im in enumerate(pick):
    o.paste(im.crop((0, 45, 480, 205)), (i % 3 * 484, i // 3 * 164)); d.text((i % 3 * 484 + 4, i // 3 * 164 + 2), f"{i * (len(shots) // 9) / FPS:.1f} s", fill=(180, 0, 0))
o.save(f"{out}.png")
