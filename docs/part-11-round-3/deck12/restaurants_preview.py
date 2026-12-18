"""Le Bistro and Los Lobos (12AK) as redrawn, laid into the running game at 12% and 20% (nothing of it placed yet):
restaurants-preview.png (both whole, labelled), restaurants-preview-full.png (the game's full view, 20%)."""
import base64, io, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/restaurants")]
import playtest as pt, walk, roughs, build_restaurants as br
from playtest import exact_x, wait, wait_js
from PIL import Image, ImageDraw, ImageFont, ImageOps
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 20)
def url(im):
    f = io.BytesIO(); im.save(f, "PNG"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
def lay(b, wash):
    rooms = br.rooms(wash); chair, table = br.place(wash)
    pics = [(f"r-{n}", im, x, 288, 3.02) for (n, (im, _)), x in zip(rooms.items(), (10176, 10464))]
    # (the couple's place: the window's middle, px 206 of the room)
    pics += [("r-ca", chair, 10176 + 172 - 3, 376, 3.11), ("r-cb", ImageOps.mirror(chair), 10176 + 240 - 62, 376, 3.11), ("r-t", table, 10176 + 206 - 33, 376, 3.13)]
    for n, k, x in (("r-fa", "bistro", 10176), ("r-fb", "lobos", 10464)):
        pics.append((n, getattr(roughs, k)("b").crop((0, 128, 288, 132)).convert("RGBA"), x, 416, 6.01))
    b.eval(f"""(() => {{ const s = {S}; for (const o of s.worldLayer.list) {{ const n = String(o.frame?.name ?? '');
        if (o.x > 10180 && o.x < 10735 && o.y > 280 && o.y < 420 && (/bistro-|painting-flowers|chandelier|cantina|margarita|mexican|tacos|chili|saguaro/.test(n) || ['Le Bistro', 'Los Lobos'].includes(o.text) || o.texture?.key === 'people')) o.setAlpha(0), o.setPosition(-9999, 0); }}
        for (const [n, x] of [['bistro', 10176], ['lobos', 10464]]) ; return 1; }})()""")
    for (n, (_, panes)), x in zip(rooms.items(), (10176, 10464)):
        for a, y, w, h in panes: b.eval(f"{S}.windowView.mask.fillRect({x + a}, {288 + y}, {w}, {h}); 1")
    for n, im, x, y, dep in pics:
        b.eval(f"{S}.textures.addBase64('{n}', '{url(im.convert('RGBA'))}'); 1"); wait_js(b, f"{S}.textures.exists('{n}')", 5)
        b.eval(f"{S}.worldLayer.add({S}.add.image({x}, {y}, '{n}').setOrigin(0).setDepth({dep})); 1")
    b.eval(f"""(() => {{ const s = {S}; const c = s.addCheckpoint('mock', 10764, {pt.D12}, {{ door: null, lamp: 'lamp-ceiling' }}); c.rise = 92;
      c.lamp.setOrigin(0.5, 0.5).setAngle(-90).setPosition(10752, 324); c.glow.setPosition(10752, 324); c.glow.setCrop(14, 0, 18, 32); s.lightCheckpoint(c, false); return 1; }})()""")
wide, full = [], []
b = pt.Browser(stepped=True)
try:
    for wash in (0.12, 0.20):
        b.open("?reset&play&at=terrace&did=bb1,bb5&regions=1,2,3,4,5,6,7&cards=all", start=None); wait(0.5); lay(b, wash)
        ims = []
        for m in (203.4, 211.0):
            b.teleport(exact_x(m), pt.D12); wait(1.2); ims.append((round(b.eval(f"{S}.cameras.main.worldView.x")), walk.snap(b).convert("RGB"))); vy = b.eval(f"{S}.cameras.main.worldView.y")
        full = ims; y = round(pt.D12 - vy); o = Image.new("RGB", (640, 164)); x0 = 10150
        for vx, im in ims: o.paste(im.crop((max(0, x0 - vx), y - 140, im.width, y + 24)), (max(0, vx - x0), 0))
        wide.append((f"washed {round(wash * 100)}%", o))
    print(b.errors[:3])
finally: b.close()
s = 3; o = Image.new("RGB", (640 * s, len(wide) * (164 * s + 34)), "white"); d = ImageDraw.Draw(o)
for i, (n, im) in enumerate(wide): d.text((8, i * (164 * s + 34) + 5), n, "black", F), o.paste(im.resize((640 * s, 164 * s), 0), (0, i * (164 * s + 34) + 30))
o.save(OUT / "restaurants-preview.png")
o = Image.new("RGB", (970 * 2, 540), "white")
for j, (_, im) in enumerate(full): o.paste(im.resize((960, 540), 0), (j * 980, 0))
o.save(OUT / "restaurants-preview-full.png")
