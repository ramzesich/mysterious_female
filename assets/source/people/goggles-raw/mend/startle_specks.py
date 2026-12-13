"""Snorkel kid D's startle, frame 1 (after largest_part.py): the generator's pale-blue, grey and blue specks by his shins
(rows 60 and down: none of those colours is in his legs, shorts or flip-flops) taken out, in raw/sno-startle1-clean/."""
from PIL import Image
from pathlib import Path
H = Path(__file__).resolve().parent.parent
f = H / "raw" / "sno-startle1-clean" / "1.png"
im = Image.open(f).convert("RGBA")
n = 0
for y in range(60, 80):
    for x in range(96):
        p = im.getpixel((x, y))
        if p[3] and p[:3] in ((0x8a, 0xb3, 0xc6), (0x59, 0x60, 0x61), (0x2d, 0x78, 0xb9)):
            im.putpixel((x, y), (0, 0, 0, 0)); n += 1
im.save(f)
print(n, "px")
