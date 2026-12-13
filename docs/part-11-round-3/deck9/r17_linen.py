"""Finding 4, VJ: the three linen loads (VM folded, VN pillows, VO bundles) on his own trolley, in the game's view. r17-linen.png."""
import pickle, re, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
t = (HERE / "r16_rough.py").read_text("utf8")
a, z = t.index("b = pt.Browser("), t.index("# --- Composed at the game's offsets ---")
raw = {k: (Image.frombytes("RGB", v[1], v[0]), v[2], v[3]) for k, v in pickle.load(open(Path(tempfile.gettempdir()) / "r16.pkl", "rb")).items()}
g = {"__file__": str(HERE / "r16_rough.py"), "__name__": "r16", "raw": raw}
exec(compile(t[:a] + t[z:t.index("out = []")], "r16", "exec"), g)
L = g["ROOT"] / "assets/source/things/tries/linen-load"
def load(n):
    """The load alone, its foot on the top rail: what stands over the rail, the trolley's far post taken out of it."""
    im = Image.open(L / f"raw-{n}.png").convert("RGBA"); r = Image.open(L / f"rough-{n}.png").convert("RGBA")
    top = im.crop((0, 0, 60, 79))
    for y in range(60, 79):
        for x in range(47, 60): top.putpixel((x, y), (0, 0, 0, 0))
    return top
s = Image.new("RGB", (3 * 250 + 20, 166), (20, 20, 28)); d = ImageDraw.Draw(s)
for i, (n, k) in enumerate((("folded", "VM"), ("pillows", "VN"), ("bundles", "VO"))):
    im, sx, fy = g["scene"]("a")
    p, mid, rail = g["trolley_in"](g["person"](g["A"]["tug"][5]))
    px = g["X"](182) - sx - mid; py = fy - 80
    im.alpha_composite(load(n), (px + mid - 31, py + rail - 79)); im.alpha_composite(p, (px, py))
    im.alpha_composite(g["bub"], (px + 20 - g["bub"].width // 2 - 8, py + 18 - g["bub"].height - 3))
    im.alpha_composite(g["her"]("stand", 0, False), (g["X"](179.75) - sx - 42, fy - 83))
    s.paste(im.crop((215, fy - 138, 465, fy + 14)).convert("RGB"), (i * 260, 14)); d.text((i * 260 + 4, 1), k, fill=(255, 255, 255))
s.resize((s.width * 3, s.height * 3), Image.NEAREST).save(HERE / "r17-linen.png")
