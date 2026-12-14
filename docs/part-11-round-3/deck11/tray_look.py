"""The mojito's tray, the tries in her hands in the running game, standing and running: ../tray-looks.png"""
import sys, io, base64
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
T = ROOT / "assets/source/things/tray-mojito/sized"
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
b = begin(); cells = []
try:
    w = region8(b)
    for n, let in (("0", "now"), ("1", "11Z"), ("2", "11AA"), ("3", "11AB"), ("4", "11AC")):
        at(w, 11, 157.2, "right", "cocktail")
        if n != "0":
            im = Image.open(T / f"{n}.png"); o = io.BytesIO(); im.save(o, "PNG"); key = f"mt{n}"
            b.eval(f"new Promise(d => {{ const s = {S}; s.textures.once('addtexture-{key}', d); s.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(o.getvalue()).decode()}'); }})", settle=True)
            b.eval(f"""(() => {{ const c = {W}.carryBox, up = c.update.bind(c); c.items[0].setTexture('{key}');
                if (!window.__cu) {{ window.__cu = up; c.update = () => {{ window.__cu(); const [tr, gl] = c.items; if (tr && gl) gl.y = tr.y - 3; }}; }} }})()""")
        b.wait(0.4); im1 = walk.snap(b); x1 = round(b.state()["x"] - b.eval(f"{S}.cameras.main.worldView.x"))
        cells.append((let, im1.crop((x1 - 26, 96, x1 + 40, 170))))
finally:
    b.close()
k = 6; s = Image.new("RGB", (len(cells) * (66 * k + 6), 74 * k), (20, 20, 28))
for i, (t, c) in enumerate(cells):
    c = c.resize((66 * k, 74 * k), 0); ImageDraw.Draw(c).text((8, 4), t, font=F, fill=(20, 20, 40)); s.paste(c, (i * (66 * k + 6), 0))
s.save(OUT.parent / "tray-looks.png"); print(s.size)
