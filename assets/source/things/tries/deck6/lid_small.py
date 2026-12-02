"""The cup's lid at 14 px for 11 (2026-12-02): try 4 (`lid4.png`, 16 x 16 canvas, job b2a95ef6-2912-4e41-bd22-438f73d88de5)
is round at the size wanted but drawn in its own colours (a pure black outline, a harsh red, teal greys) with a figure-8
on the lid; try 3 (`lid3.png`, job 0bbd4ba2-56e0-437c-b2b0-10ed910ecdf7) has the set's colours at 18 px, the cymbal's
size. So try 4's every pixel goes on try 3's nearest colour, and inside its inner ring (the 8) the lid's own flat white:
`lid-14.png`.    python lid_small.py"""
from collections import Counter

from PIL import Image

src = Image.open("lid4.png").convert("RGBA")
src = src.crop(src.getbbox())
ref = Image.open("lid3.png").convert("RGBA")
pal = [c[:3] for c, n in Counter(ref.getdata()).items() if c[3] > 40]
flat = Counter(c[:3] for c in ref.getdata() if c[3] > 40 and min(c[:3]) > 190).most_common(1)[0][0]
out = Image.new("RGBA", src.size)
w, h = src.size
cx, cy = (w - 1) / 2, (h - 1) / 2
for y in range(h):
    for x in range(w):
        c = src.getpixel((x, y))
        if c[3] < 40:
            continue
        if (x - cx) ** 2 + (y - cy) ** 2 <= 3.2 ** 2:
            out.putpixel((x, y), (*flat, 255))       # (the figure-8: the lid's flat white)
            continue
        n = min(pal, key=lambda p: sum((p[i] - c[i]) ** 2 for i in range(3)))
        out.putpixel((x, y), (*n, 255))
out.save("lid-14.png")
print(out.size, flat)
