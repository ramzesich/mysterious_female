"""A clip's raw frames in rows: python strip.py <clip> <x0> <x1> <y0> <y1> [scale] [per row]: tries/strip-<clip>.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; n = sys.argv[1]; x0, x1, y0, y1 = map(int, sys.argv[2:6]); S = int(sys.argv[6]) if len(sys.argv) > 6 else 4; N = int(sys.argv[7]) if len(sys.argv) > 7 else 6
L = sorted((H / "tries" / n).glob("*.png")); w, h = (x1 - x0) * S, (y1 - y0) * S; o = Image.new("RGB", (w * min(N, len(L)), h * -(-len(L) // N))); d = ImageDraw.Draw(o)
for i, f in enumerate(L): p = (i % N * w, i // N * h); o.paste(Image.open(f).convert("RGB").crop((x0, y0, x1, y1)).resize((w, h), 0), p); d.text((p[0] + 4, p[1] + 2), str(i), "white", ImageFont.load_default(18))
o.save(H / "tries" / f"strip-{n}.png"); print(o.size)
