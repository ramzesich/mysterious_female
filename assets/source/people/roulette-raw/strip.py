"""A clip's raw frames on one sheet (a preview): strip.py <out.png> <clip> ... : each frame numbered, the figure enlarged."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; Z, B = 4, (10, 22, 78, 64)
R = []
for n in sys.argv[2:]: R.append((n, [Image.open(p).convert("RGB") for p in sorted((H / "tries" / n).glob("*.png"))]))
W, T = (B[2] - B[0]) * Z, (B[3] - B[1]) * Z; rows = sum(-(-len(f) // 7) for _, f in R); o = Image.new("RGB", (7 * W, rows * (T + 12))); d = ImageDraw.Draw(o); y = 0
for n, f in R:
    for i, im in enumerate(f): X, Y = i % 7 * W, y + i // 7 * (T + 12); o.paste(im.crop(B).resize((W, T), 0), (X, Y + 12)); d.text((X + 2, Y), f"{n} {i}", fill=(255, 214, 80))
    y += -(-len(f) // 7) * (T + 12)
o.save(sys.argv[1])
