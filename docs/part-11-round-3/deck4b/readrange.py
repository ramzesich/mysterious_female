"""readsheet.py for a range of frames: name box from to zoom (into gifs/<name>-read-<from>.png)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
G = Path(__file__).parent / "gifs"
name, box = sys.argv[1], tuple(int(v) for v in sys.argv[2].split(","))
a, b, zoom = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 1
s = Image.open(G / f"{name}-sheet.png").convert("RGB")
w, h, per = 480, 270, 8
frames = []
for i in range(a, b):
    x, y = (i % per) * w, (i // per) * (h + 12) + 12
    if y + h > s.height:
        break
    frames.append((i, s.crop((x, y, x + w, y + h)).crop(box).resize(((box[2] - box[0]) * zoom, (box[3] - box[1]) * zoom), Image.NEAREST)))
fw, fh = frames[0][1].size
cols = max(1, 1600 // fw)
rows = (len(frames) + cols - 1) // cols
out = Image.new("RGB", (cols * fw, rows * (fh + 10)), (255, 255, 255))
d = ImageDraw.Draw(out)
for k, (i, f) in enumerate(frames):
    x, y = (k % cols) * fw, (k // cols) * (fh + 10)
    out.paste(f, (x, y + 10))
    d.text((x + 2, y - 1), str(i), fill=(200, 0, 0))
out.save(G / f"{name}-read-{a}.png")
print(G / f"{name}-read-{a}.png", len(frames), out.size)
