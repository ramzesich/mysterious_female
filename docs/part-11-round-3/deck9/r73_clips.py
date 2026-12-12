"""Row 73's raw clips laid out frame by frame (3x), each frame's outline and floor measured:
docs/part-11-round-3/deck9/r73-clips-<names>.png.   python r73_clips.py drive1 drive2 ..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "assets/source/people/scooter-raw"
names = sys.argv[1:]
Z = 3
rows = []
stand = np.array(Image.open(R / "pad/east.png").convert("RGBA")).astype(int)
for n in names:
    p = R / "raw" / n
    fr = sorted(p.glob("*.png")) if p.is_dir() else [R / "raw" / f"{n}.png"]
    ims = [Image.open(f).convert("RGBA") for f in fr]
    info = []
    for im in ims:
        a = np.array(im).astype(int)
        diff = int(((np.abs(a - stand).sum(2) > 80) & ((a[..., 3] > 0) | (stand[..., 3] > 0))).sum())
        info.append((im.getbbox(), diff))
    print(n, [(b[1], b[3], d) for b, d in info])
    W = ims[0].width * Z
    row = Image.new("RGB", (len(ims) * (W + 4), ims[0].height * Z + 14), (236, 226, 196))
    d = ImageDraw.Draw(row)
    for i, im in enumerate(ims):
        big = im.resize((im.width * Z, im.height * Z), Image.NEAREST)
        row.paste(big, (i * (W + 4), 14), big)
        d.line([(i * (W + 4), 14 + 78 * Z), (i * (W + 4) + W, 14 + 78 * Z)], fill=(180, 60, 60))
        d.text((i * (W + 4) + 2, 1), f"{n} {i}", fill=(0, 0, 0))
    rows.append(row)
H = sum(r.height for r in rows)
W = max(r.width for r in rows)
out = Image.new("RGB", (W, H), (255, 255, 255))
y = 0
for r in rows:
    out.paste(r, (0, y)); y += r.height
out.save(Path(__file__).parent / f"r73-clips-{'-'.join(names)}.png")
