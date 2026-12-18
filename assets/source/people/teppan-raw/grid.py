"""Raw frames on a pixel grid: python grid.py <clip> <x0> <x1> <y0> <y1> <scale> <per row> <frame> ...: tries/grid-<clip>.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; n = sys.argv[1]; x0, x1, y0, y1, S, N = map(int, sys.argv[2:8]); L = sys.argv[8:]; w, h = (x1 - x0) * S, (y1 - y0) * S; F = ImageFont.truetype("arial.ttf", 11)
o = Image.new("RGB", ((w + 6) * N, (h + 6) * -(-len(L) // N)), "white"); d = ImageDraw.Draw(o)
for k, i in enumerate(L):
    X, Y = k % N * (w + 6), k // N * (h + 6); o.paste(Image.open(H / f"tries/{n}/{int(i):02d}.png").convert("RGB").crop((x0, y0, x1, y1)).resize((w, h), 0), (X, Y))
    for x in range(x0 + (-x0) % 5, x1, 5): d.line((X + (x - x0) * S, Y, X + (x - x0) * S, Y + h), fill=(90, 90, 90)); d.text((X + (x - x0) * S + 1, Y), str(x), "yellow", F)
    for y in range(y0 + (-y0) % 5, y1, 5): d.line((X, Y + (y - y0) * S, X + w, Y + (y - y0) * S), fill=(90, 90, 90)); d.text((X + 1, Y + (y - y0) * S), str(y), "yellow", F)
    d.text((X + w - 26, Y + h - 16), "#" + i, "white", F)
o.save(H / f"tries/grid-{n}.png"); print(o.size)
