"""Every clip of deck 4's tries as a row of frames on one floor line (2x), for the frame-by-frame check."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "assets/source/people/tries-deck4"
names = sys.argv[1:] or sorted(p.name for p in T.iterdir())
rows = []
for n in names:
    for d in sorted((T / n).iterdir()):
        if d.is_dir():
            fs = sorted(d.glob("*.png"), key=lambda p: int(p.stem) if p.stem.isdigit() else 99)
            rows.append((f"{n}/{d.name}", [Image.open(f).convert("RGBA") for f in fs]))
z, c = 2, 96
W = max(len(f) for _, f in rows) * c * z
out = Image.new("RGB", (W, len(rows) * (c * z + 14)), (200, 225, 240))
d = ImageDraw.Draw(out)
for r, (n, fs) in enumerate(rows):
    y = r * (c * z + 14)
    d.text((2, y), n, fill=(0, 0, 0))
    for k, f in enumerate(fs):
        im = f.resize((f.width * z, f.height * z), Image.NEAREST)
        out.paste(im, (k * c * z, y + 12 + (c - f.height) * z), im)
        d.line([(k * c * z, y + 12 + c * z - 1), ((k + 1) * c * z - 2, y + 12 + c * z - 1)], fill=(150, 150, 150))
out.save(Path(__file__).parent / ("strips-" + "-".join(names) + ".png"))
print(Path(__file__).parent / ("strips-" + "-".join(names) + ".png"))
