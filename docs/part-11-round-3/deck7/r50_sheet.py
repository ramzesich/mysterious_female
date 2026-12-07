"""Clips on one sheet, 3x, a row each: python r50_sheet.py out.png folder ..."""
import sys
from pathlib import Path
from PIL import Image
out, fs = sys.argv[1], sys.argv[2:]
ROOT = Path(__file__).resolve().parents[3]
rows = []
for f in fs:
    ps = sorted((ROOT / f).glob("*.png"), key=lambda p: int(p.stem))
    rows.append([Image.open(p).convert("RGBA").crop((8, 8, 88, 94)) for p in ps])
W = max(len(r) for r in rows)
Z = 2
lines = []
for r in rows:
    for k in range(0, len(r), 11):
        lines.append(r[k:k + 11])
sh = Image.new("RGB", (11 * 80 * Z, len(lines) * 88 * Z), (95, 30, 40))
for y, r in enumerate(lines):
    for x, im in enumerate(r):
        b = im.resize((80 * Z, 86 * Z), Image.NEAREST)
        sh.paste(b, (x * 80 * Z, y * 88 * Z), b)
sh.save(Path(__file__).with_name(out))
