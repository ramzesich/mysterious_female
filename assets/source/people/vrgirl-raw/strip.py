"""Every frame of the clips on strips, 9 a row, 1.5x on green, the floor's row (93) ruled: docs/part-11-round-3/deck7/pt7-strips.png
    python strip.py <clip> ..."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
O = H.parents[3] / "docs/part-11-round-3/deck7"
rows = []
for n in sys.argv[1:]:
    ims = [Image.open(p).convert("RGBA") for p in sorted((H / "clips" / n).glob("*.png"), key=lambda p: int(p.stem))]
    print(n, [i.getbbox() for i in ims])
    for k in range(0, len(ims), 9):
        o = Image.new("RGB", (9 * 112, 96), (90, 150, 90))
        for j, i in enumerate(ims[k:k + 9]):
            o.paste(i, (j * 112, 0), i)
            ImageDraw.Draw(o).text((j * 112 + 2, 1), f"{n[:5]}{k + j}", fill="white")
        ImageDraw.Draw(o).line([(0, 94), (o.width, 94)], fill=(255, 255, 0))
        rows.append(o)
W = Image.new("RGB", (1008, sum(r.height for r in rows)))
for i, r in enumerate(rows):
    W.paste(r, (0, 96 * i))
W.resize((W.width * 3 // 2, W.height * 3 // 2), 0).save(O / "pt7-strips.png")
