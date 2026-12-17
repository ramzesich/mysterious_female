"""A clip's frames from PixelLab: python fetch.py <job> <name> <frames>  -> raw/<name>/00.png ..., and tries/<name>-strip.png."""
import sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
job, name, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
d = H / "raw" / name; d.mkdir(parents=True, exist_ok=True)
for i in range(n + 1):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
    (d / f"{i:02d}.png").write_bytes(urllib.request.urlopen(r).read())
ims = [Image.open(d / f"{i:02d}.png").convert("RGBA") for i in range(n + 1)]
w, h = ims[0].size; cols = 7; rows = -(-len(ims) // cols)
o = Image.new("RGBA", (cols * w, rows * h))
for i, m in enumerate(ims): o.alpha_composite(m, (i % cols * w, i // cols * h))
o = o.resize((o.width * 3, o.height * 3), Image.NEAREST); g = ImageDraw.Draw(o)
for i in range(len(ims)): g.text((i % cols * w * 3 + 4, i // cols * h * 3 + 2), str(i), fill=(0, 0, 0))
o.save(H / f"tries/{name}-strip.png")
