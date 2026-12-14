"""One picture of a job into tries/<name>.png:  python fetch.py <name> <job> [<name> <job> ...]; all laid out 8x in tries/<last name>-sheet.png."""
import sys, urllib.request
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent / "tries"
a = sys.argv[1:]; ims = []
for n, j in zip(a[::2], a[1::2]):
    p = H / f"{n}.png"
    if not p.exists():
        r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{j}/download", headers={"User-Agent": "Mozilla/5.0"})
        p.write_bytes(urllib.request.urlopen(r, timeout=120).read())
    ims.append(Image.open(p).convert("RGBA"))
Z = 7
s = Image.new("RGBA", (sum(i.width * Z + 6 for i in ims), max(i.height for i in ims) * Z), (120, 170, 205, 255)); x = 0
for i in ims:
    s.alpha_composite(i.resize((i.width * Z, i.height * Z), 0), (x, 0)); x += i.width * Z + 6
s.save(H / f"{a[-2]}-sheet.png"); print(s.size, [i.getbbox() for i in ims])
