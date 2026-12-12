"""The golfer's raw clips as strips at 4x on the lobby's wall colour, the floor row marked, each frame's lowest row
printed: python assets/source/people/golfer-raw/strips.py CLIP [CLIP ...] -> docs/part-11-round-3/deck9/r6-<clip>.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parent
OUT = R.parents[3] / "docs/part-11-round-3/deck9"
Z = 4
for name in sys.argv[1:]:
    src = R / "raw" / name
    frames = sorted(src.glob("*.png")) if src.is_dir() else [R / "raw" / f"{name}.png"]
    ims = [Image.open(f).convert("RGBA") for f in frames]
    w, h = ims[0].size
    strip = Image.new("RGBA", (w * len(ims), h), (178, 96, 72, 255))
    lows = []
    for i, im in enumerate(ims):
        strip.alpha_composite(im, (i * w, 0))
        lows.append(im.getbbox()[3] - 1 if im.getbbox() else None)
    big = strip.resize((strip.width * Z, h * Z), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for i in range(len(ims)):
        d.line([(i * w * Z, 0), (i * w * Z, h * Z)], fill=(0, 0, 0), width=1)
        d.text((i * w * Z + 3, 2), str(i), fill=(255, 255, 255))
    d.line([(0, 78 * Z), (big.width, 78 * Z)], fill=(255, 220, 0), width=1)
    big.convert("RGB").save(OUT / f"r6-{name}.png")
    print(name, len(ims), "lowest rows", lows)
