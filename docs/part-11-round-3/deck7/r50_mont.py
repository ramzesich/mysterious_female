"""Moments of r50-live-<case>.gif: python r50_mont.py out.png case:t,t,t ..."""
import sys
from PIL import Image
out, specs = sys.argv[1], sys.argv[2:]
ims = []
for sp in specs:
    c, ts = sp.split(":")
    g = Image.open(f"r50-live-{c}.gif")
    ends, t = [], 0
    for i in range(g.n_frames):
        g.seek(i); t += g.info["duration"]; ends.append(t)
    for q in ts.split(","):
        ms = float(q) * 1000 - 1
        i = next((k for k, e in enumerate(ends) if e > ms), g.n_frames - 1)
        g.seek(i); ims.append(g.convert("RGB").crop((200, 120, 960, 360)))
W = 2
sh = Image.new("RGB", (W * 766, (len(ims) + 1) // 2 * 244), (255, 255, 255))
for k, im in enumerate(ims):
    sh.paste(im, (k % W * 766, k // W * 244))
sh.save(out)
