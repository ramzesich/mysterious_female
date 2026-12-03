"""Every n-th frame of a GIF in a column (for looking at a recording): python r83_gif_sheet.py <gif> <n> <out>."""
import sys
from PIL import Image

g = Image.open(sys.argv[1])
n = int(sys.argv[2])
fr = []
i = 0
try:
    while True:
        g.seek(i)
        if i % n == 0:
            fr.append(g.convert("RGB").copy())
        i += 1
except EOFError:
    pass
w, h = fr[0].size
cols = 2
out = Image.new("RGB", (cols * (w + 4), ((len(fr) + cols - 1) // cols) * (h + 4)), (255, 255, 255))
for k, f in enumerate(fr):
    out.paste(f, ((k % cols) * (w + 4), (k // cols) * (h + 4)))
out.save(sys.argv[3])
print(len(fr), out.size)
