"""The wedding cake 12O on each of the four trays, in her hands in the running game: cake-tray.png."""
import sys, io, base64
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; F = ImageFont.truetype("arialbd.ttf", 20); T = ROOT / "assets/source/things"
c = Image.open(T / "wedding-cake/tries/12O.png").convert("RGBA"); c = c.crop(c.getbbox()); L = []
b = pt.Browser(stepped=True)
def put(key, im, i):
    f = io.BytesIO(); im.save(f, "PNG"); b.eval(f"{S}.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(f.getvalue()).decode()}'); 1")
    pt.wait_js(b, f"{S}.textures.exists('{key}')", 3); b.eval(f"{W}.carryBox.items[{i}].setTexture('{key}').setOrigin(0.5, 1); 1")
try:
    b.open("?reset&play&at=champs&did=bb1,bb5,engineer,horn,lady,table,cake_asked&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(1)
    b.eval(f"{W}.carryBox.take('cake'); 1"); b.teleport(pt.exact_x(124), 416); b.hold("left", 0.25); pt.wait(1.6); put("cake12o", c, 1)
    for n in ("12R", "12S", "12T", "12U"):
        im = Image.open(T / f"tray-cake/sized/{n}.png").convert("RGBA"); lip = 0 if n == "12S" else 1
        # (What stands on it stands on its row `lip`: the cake's picture given that many empty rows or more, the game putting it on the tray's second row up.)
        put(f"tray-x{n}", im, 0); b.eval(f"{W}.carryBox.wobble = 0; 1"); pt.wait(0.05)
        b.eval(f"(q => {{ const u = q.update.bind(q); q.update = () => {{ u(); const [t, k] = q.items; if (k) k.y = t.y - t.height + 1 + {lip}; }}; q.update(); }})({W}.carryBox); 1"); pt.wait(0.05)
        L.append((n, walk.snap(b).convert("RGB").crop((190, 75, 290, 180))))
finally: b.close()
z = 4; w, h = 100 * z, 105 * z; o = Image.new("RGB", (4 * (w + 8) - 8, h + 32), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(L): d.text((i * (w + 8) + 4, 6), t, fill="black", font=F); o.paste(im.resize((w, h), 0), (i * (w + 8), 32))
o.save(HERE / "cake-tray.png"); print(o.size)
