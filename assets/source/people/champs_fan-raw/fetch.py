"""A clip's raw frames: python fetch.py <name> <job> <n>  -> raw/<name>/NN.png and tries/raw-<name>.png, a sheet of them"""
import sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; name, job, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); d = H / "raw" / name; d.mkdir(parents=True, exist_ok=True); L = []
for i in range(n + 1):
    f = d / f"{i:02d}.png"
    if not f.exists(): f.write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})).read())
    L.append(Image.open(f).convert("RGB"))
S, C = 2, 9; w, h = 96, 112; o = Image.new("RGB", (C * w * S, -(-len(L) // C) * h * S)); g = ImageDraw.Draw(o)
for i, m in enumerate(L):
    x, y = i % C * w * S, i // C * h * S; o.paste(m.resize((w * S, h * S), 0), (x, y)); g.text((x + 4, y + 2), f"{name} {i}", fill=(120, 0, 0), font=ImageFont.load_default(18))
o.save(H / f"tries/raw-{name}.png"); print(o.size)
