"""python grid.py out.png <dir or png> ...: every frame, numbered, 2x, eight to a row."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
T = Path(__file__).resolve().parent / "tries"; F = ImageFont.truetype("arialbd.ttf", 14); L = []
for a in sys.argv[2:]:
    p = T / a; L += [(f"{a} {f.stem}", f) for f in sorted(p.glob("*.png"))] if p.is_dir() else [(a, T / f"{a}.png")]
w, h = Image.open(L[0][1]).size; o = Image.new("RGB", (8 * w * 2, -(-len(L) // 8) * (h * 2 + 18)), "white"); d = ImageDraw.Draw(o)
for i, (t, f) in enumerate(L): x, y = i % 8 * w * 2, i // 8 * (h * 2 + 18); d.text((x + 3, y + 1), t, "black", F); o.paste(Image.open(f).convert("RGB").resize((w * 2, h * 2), 0), (x, y + 18))
o.save(T / sys.argv[1])
