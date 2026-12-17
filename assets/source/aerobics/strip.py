import sys
from pathlib import Path
from PIL import Image, ImageDraw
T = Path(__file__).resolve().parent / "tries"; rows = []
for n in sys.argv[2:]:
    fs = [Image.open(T / n / f"{i}.png").convert("RGBA") for i in range(len(list((T / n).glob("*.png"))))]; rows.append((n, fs))
z = 3; w = max(sum(f.width for f in fs) for _, fs in rows) * z; o = Image.new("RGB", (w, sum(fs[0].height * z for _, fs in rows)), (240, 218, 190)); y = 0
for n, fs in rows:
    x = 0
    for i, f in enumerate(fs): g = f.resize((f.width * z, f.height * z), 0); o.paste(g, (x, y), g); ImageDraw.Draw(o).text((x + 4, y + 4), f"{n} {i} {f.getbbox()}", fill="black"); x += g.width
    y += fs[0].height * z
o.save(T / sys.argv[1]); print(o.size)
