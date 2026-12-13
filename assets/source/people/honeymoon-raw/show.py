"""A clip's frames enlarged and numbered: python show.py <out.png> <scale> <per row> <name> [<name> ...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
out, k, per = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
H = Path(__file__).resolve().parent
fs = [(n, f) for n in sys.argv[4:] for f in sorted((H / "clips" / n).glob("*.png"))]
w, h = Image.open(fs[0][1]).size
rows = -(-len(fs) // per)
s = Image.new("RGB", (per * w * k, rows * h * k), (233, 222, 200))
d = ImageDraw.Draw(s)
for i, (n, f) in enumerate(fs):
    im = Image.open(f).convert("RGBA").resize((w * k, h * k), 0)
    s.paste(im, (i % per * w * k, i // per * h * k), im)
    d.text((i % per * w * k + 4, i // per * h * k + 2), f"{n} {f.stem}", fill="red", font_size=14)
s.save(out)
