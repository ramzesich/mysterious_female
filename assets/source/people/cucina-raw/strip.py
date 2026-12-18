"""python strip.py <clip> <x0> <x1> [zoom]: a clip's raw frames, one half of the picture, on one sheet (to TEMP)."""
import sys, os, glob
from PIL import Image, ImageDraw
n, x0, x1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); z = int(sys.argv[4]) if len(sys.argv) > 4 else 4
F = sorted(glob.glob(f"tries/{n}/*.png")); c = 9; w, h = (x1 - x0) * z, 62 * z
o = Image.new("RGB", (c * (w + 4), ((len(F) + c - 1) // c) * (h + 4))); d = ImageDraw.Draw(o)
for i, f in enumerate(F):
    o.paste(Image.open(f).convert("RGB").crop((x0, 28, x1, 90)).resize((w, h), 0), (i % c * (w + 4), i // c * (h + 4))); d.text((i % c * (w + 4) + 3, i // c * (h + 4) + 2), str(i), fill=(255, 255, 0))
o.save(os.environ["LOCALAPPDATA"] + f"/Temp/bumbusik-npc/bgnpc/strip-{n}.png")
