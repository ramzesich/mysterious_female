"""python tile.py <clip> <frames> <cols> <scale>: the clip's frames tiled, numbered."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent / "tries"; n, k, c, z = sys.argv[1], *map(int, sys.argv[2:5])
im = [Image.open(H / n / f"{i:02d}.png").convert("RGB") for i in range(k)]; w, h = im[0].width * z + 4, im[0].height * z + 4
o = Image.new("RGB", (c * w, -(-k // c) * h), "white"); d = ImageDraw.Draw(o)
for i, p in enumerate(im): o.paste(p.resize((w - 4, h - 4), 0), (i % c * w, i // c * h)); d.text((i % c * w + 4, i // c * h + 2), str(i), fill="white")
o.save(H / f"{n}.png")
