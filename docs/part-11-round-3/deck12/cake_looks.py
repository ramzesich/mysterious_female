"""The new small cake in her hands, in the running game, and how its tiers lean: cake-looks.png, cake-lean.png."""
import sys, io, base64
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; F = ImageFont.truetype("arialbd.ttf", 20)
T = {"12O": (12, 20), "12P": (12, 20), "12Q": (13, 21)}      # the rows where the middle and the bottom tier begin
def cake(n):
    i = Image.open(ROOT / f"assets/source/things/wedding-cake/tries/{n}.png").convert("RGBA"); return i.crop(i.getbbox())
def lean(im, rows, k):
    """k -1 to 1: the middle tier slides 3 px, the top one 7, whole px, each tier as it is."""
    o = Image.new("RGBA", (im.width + 16, im.height)); a, b = rows
    for y0, y1, d in ((b, im.height, 0), (a, b, round(3 * k)), (0, a, round(7 * k))):
        o.alpha_composite(im.crop((0, y0, im.width, y1)), (8 + d, y0))
    return o
def b64(im): f = io.BytesIO(); im.save(f, "PNG"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
b = pt.Browser(stepped=True); n = 0
def show(im):
    global n
    if im is not None:
        n += 1; b.eval(f"(() => {{ window.__ok = 0; const s = {S}; s.textures.once('addtexture-t{n}', () => window.__ok = 1); s.textures.addBase64('t{n}', '{b64(im)}'); return 1; }})()")
        pt.wait_js(b, f"{S}.textures.exists('t{n}')", 3); b.eval(f"{W}.carryBox.items.at(-1).setTexture('t{n}').setOrigin(0.5, 1); 1")
    b.eval(f"{W}.carryBox.wobble = 0; 1"); pt.wait(0.05); return walk.snap(b).convert("RGB").crop((170, 60, 310, 190))
def sheet(L, cols, out, z=3):
    w, h = L[0][1].width * z, L[0][1].height * z; o = Image.new("RGB", (cols * (w + 8) - 8, -(-len(L) // cols) * (h + 36)), "white"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(L): x, y = i % cols * (w + 8), i // cols * (h + 36); d.text((x + 4, y + 6), t, fill="black", font=F); o.paste(im.resize((w, h), 0), (x, y + 32))
    o.save(HERE / out); print(out, o.size)
try:
    b.open("?reset&play&at=champs&did=bb1,bb5,engineer,horn,lady,table,cake_asked&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(1)
    b.eval(f"{W}.carryBox.take('cake'); 1"); b.teleport(pt.exact_x(124), 416); b.hold("left", 0.25); pt.wait(1.6)
    sheet([("now", show(None))] + [(k, show(cake(k))) for k in T], 4, "cake-looks.png")
    b.eval(f"{W}.carryBox.take('cake'); 1"); pt.wait(0.3)
    sheet([(f"12O {t}", show(lean(cake("12O"), T["12O"], k)).crop((10, 25, 100, 120))) for t, k in (("about to fall back", -1), ("leaning back", -.5), ("steady", 0), ("leaning ahead", .5), ("about to fall ahead", 1))], 5, "cake-lean.png")
finally: b.close()
