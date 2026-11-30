"""A GIF's frames (its `-sheet.png`, every frame unmerged) cut to a box and laid out for reading whole."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
G = Path(__file__).parent / "gifs"
name, box = sys.argv[1], tuple(int(v) for v in sys.argv[2].split(","))
step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
zoom = int(sys.argv[4]) if len(sys.argv) > 4 else 1
s = Image.open(G / f"{name}-sheet.png").convert("RGB")
w, h, per = 480, 270, 8
n = (s.width // w) * (s.height // (h + 12))
frames = []
for i in range(n):
    x, y = (i % per) * w, (i // per) * (h + 12) + 12
    f = s.crop((x, y, x + w, y + h))
    if f.convert("L").getextrema() == (255, 255):
        break
    frames.append((i, f.crop(box).resize(((box[2] - box[0]) * zoom, (box[3] - box[1]) * zoom), Image.NEAREST)))
frames = frames[::step]
fw, fh = frames[0][1].size
cols = max(1, 1500 // fw)
rows = (len(frames) + cols - 1) // cols
out = Image.new("RGB", (cols * fw, rows * (fh + 10)), (255, 255, 255))
d = ImageDraw.Draw(out)
for k, (i, f) in enumerate(frames):
    x, y = (k % cols) * fw, (k // cols) * (fh + 10)
    out.paste(f, (x, y + 10))
    d.text((x + 2, y - 1), str(i), fill=(200, 0, 0))
out.save(G / f"{name}-read.png")
print(G / f"{name}-read.png", len(frames), out.size)
