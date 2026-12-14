"""Downloads the clips' frames into gen/<name>/<i>.png (index 0: the picture it starts from), and a strip to look at.
    python fetch.py <name> <job> <frames>"""
import io
import sys
import urllib.request
from pathlib import Path
from PIL import Image
name, job, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
d = Path(__file__).resolve().parent / "gen" / name
d.mkdir(parents=True, exist_ok=True)
ims = []
for i in range(n + 1):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
    im = Image.open(io.BytesIO(urllib.request.urlopen(r).read())).convert("RGB")
    im.save(d / f"{i:02d}.png")
    ims.append(im.crop((16, 20, 84, 94)))
w = 9
s = Image.new("RGB", (68 * w, 74 * ((n + w) // w)))
for i, im in enumerate(ims):
    s.paste(im, (i % w * 68, i // w * 74))
s.resize((s.width * 3, s.height * 3), 0).save(sys.argv[4] + f"/{name}.png")
