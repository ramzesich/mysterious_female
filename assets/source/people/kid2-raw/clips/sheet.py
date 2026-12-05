"""Frames of the raw clips in rows (x5 on the wall's colour, a line on his floor row), and the two poses beside his start.
    python sheet.py walk1 idle1 squirt1 -> sheet.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
Z = 5
rows = []
for name in sys.argv[1:]:
    p = HERE / "raw" / name
    fr = [Image.open(f).convert("RGBA") for f in sorted(p.glob("*.png"), key=lambda f: int(f.stem))] if p.is_dir() else [Image.open(HERE / "start64.png").convert("RGBA"), Image.open(HERE / "raw" / (name + ".png")).convert("RGBA")]
    rows.append((name, fr))
W = max(len(f) for _, f in rows) * 64 * Z
out = Image.new("RGB", (W, len(rows) * (64 * Z + 16)), (233, 223, 204))
d = ImageDraw.Draw(out)
for r, (name, fr) in enumerate(rows):
    for i, f in enumerate(fr):
        bg = Image.new("RGBA", f.size, (233, 223, 204, 255)); bg.alpha_composite(f)
        out.paste(bg.convert("RGB").resize((64 * Z, 64 * Z), Image.NEAREST), (i * 64 * Z, r * (64 * Z + 16)))
        b = f.getbbox()
        d.text((i * 64 * Z + 4, r * (64 * Z + 16) + 64 * Z + 2), f"{name} {i} feet {b[3] - 1 if b else '-'}", fill=(0, 0, 0))
    y = r * (64 * Z + 16) + 62 * Z
    d.line((0, y, W, y), fill=(200, 60, 60))
out.save(HERE / "sheet.png")
