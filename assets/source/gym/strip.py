"""strip.py <out> <zoom> <per row> <clips...>: clips of tries/ laid out frame by frame, numbered."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
T = Path(__file__).resolve().parent / "tries"; z, per = int(sys.argv[2]), int(sys.argv[3]); cells = []
for n in sys.argv[4:]:
    k = len(list((T / n).glob("*.png"))); row = [(f"{n} {i}", Image.open(T / n / f"{i}.png").convert("RGBA")) for i in range(k)]
    cells += [row[i:i + per] for i in range(0, k, per)]
w = max(sum(f.width * z + 4 for _, f in r) for r in cells); o = Image.new("RGB", (w, sum(r[0][1].height * z + 4 for r in cells)), (176, 196, 205)); y = 0; d = ImageDraw.Draw(o)
for r in cells:
    x = 0
    for t, f in r: g = f.resize((f.width * z, f.height * z), 0); o.paste(g, (x, y), g); d.text((x + 4, y + 4), t, fill="black"); x += g.width + 4
    y += r[0][1].height * z + 4
o.save(T / sys.argv[1]); print(o.size)
