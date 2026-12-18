"""Le Bistro and Los Lobos, the two flat looks in the running game (nothing of them built): restaurants-rough.png (both, the whole
of the two rooms, labelled), restaurants-rough-full.png (the game's full view)."""
import base64, io, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/restaurants")]
import playtest as pt, walk, roughs
from build_atrium import washed
from playtest import exact_x, wait, wait_js
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 20); WASH = 0.12
def url(im):
    f = io.BytesIO(); im.save(f, "PNG"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
def lay(b, k):
    pics = {"bistro": (washed(roughs.bistro(k).convert("RGBA"), WASH), 10176, 3.02), "lobos": (washed(roughs.lobos(k).convert("RGBA"), WASH), 10464, 3.02)}
    ch, tb = roughs.couple(); pics["chairs"] = (washed(ch, WASH), 10176, 3.11); pics["table"] = (washed(tb, WASH), 10176, 3.13)
    b.eval(f"""(() => {{ const s = {S}; for (const o of s.worldLayer.list) {{ const n = String(o.frame?.name ?? '');
        if (o.x > 10180 && o.x < 10735 && o.y > 280 && o.y < 420 && (/bistro-|painting-flowers|chandelier|cantina|margarita|mexican|tacos|chili|saguaro/.test(n) || ['Le Bistro', 'Los Lobos'].includes(o.text) || (o.texture?.key === 'people' && Math.abs(o.x - 10538) < 3))) o.setAlpha(0), o.setPosition(-9999, 0); }}
        const w = s.world.people; return 1; }})()""")
    for n, (im, x, dep) in pics.items():
        b.eval(f"{S}.textures.addBase64('r-{n}', '{url(im)}'); 1"); wait_js(b, f"{S}.textures.exists('r-{n}')", 5)
        b.eval(f"{S}.worldLayer.add({S}.add.image({x}, 288, 'r-{n}').setOrigin(0).setDepth({dep})); 1")
    # the lamp on the terrace's face of the wall, over the door, lit
    b.eval(f"""(() => {{ const s = {S}; const c = s.addCheckpoint('mock', 10764, {pt.D12}, {{ door: null, lamp: 'lamp-ceiling' }}); c.rise = 92;
      c.lamp.setOrigin(0.5, 0.5).setAngle(-90).setPosition(10752, 324); c.glow.setPosition(10752, 324); c.glow.setCrop(14, 0, 18, 32); s.lightCheckpoint(c, false); return 1; }})()""")
wide, full = [], []
b = pt.Browser(stepped=True)
try:
    for k, name in (("a", "12AJ"), ("b", "12AK")):
        b.open("?reset&play&at=terrace&did=bb1,bb5&regions=1,2,3,4,5,6,7&cards=all", start=None); wait(0.5); lay(b, k)
        ims = []
        for m in (204.2, 211.0):
            b.teleport(exact_x(m), pt.D12); wait(1.2); ims.append((round(b.eval(f"{S}.cameras.main.worldView.x")), walk.snap(b).convert("RGB"))); vy = b.eval(f"{S}.cameras.main.worldView.y")
        full.append((name, ims)); y = round(pt.D12 - vy); o = Image.new("RGB", (640, 164)); x0 = 10150
        for vx, im in ims: o.paste(im.crop((0, y - 140, im.width, y + 24)), (vx - x0, 0)) if vx >= x0 else o.paste(im.crop((x0 - vx, y - 140, im.width, y + 24)), (0, 0))
        wide.append((name, o.crop((0, 0, 640, 164))))
    print(b.errors[:3])
finally: b.close()
s = 3; o = Image.new("RGB", (640 * s, len(wide) * (164 * s + 34)), "white"); d = ImageDraw.Draw(o)
for i, (n, im) in enumerate(wide): d.text((8, i * (164 * s + 34) + 5), n, "black", F), o.paste(im.resize((640 * s, 164 * s), 0), (0, i * (164 * s + 34) + 30))
o.save(OUT / "restaurants-rough.png")
o = Image.new("RGB", (970 * 2, len(full) * 580), "white"); d = ImageDraw.Draw(o)
for i, (n, ims) in enumerate(full):
    d.text((8, i * 580 + 4), n, "black", F)
    for j, (_, im) in enumerate(ims): o.paste(im.resize((960, 540), 0), (j * 980, i * 580 + 30))
o.save(OUT / "restaurants-rough-full.png")
