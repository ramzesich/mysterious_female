"""Her hand traced in every frame of the sharing clip (TY, bite/e2): her light skin that is not where frame 0 has it
(the hand moving off the raised pair), the middle of its top 4 rows; at rest, the raised hands' top in frame 0. Written to
bite/fists.json as [x, y] in the clip's 96 x 72 canvas; bite/fists-grid.png shows each frame with its point."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw

D = Path(__file__).resolve().parent / "bite"
fr = [np.array(Image.open(D / f"e2/{i:02d}.png").convert("RGBA")).astype(int) for i in range(17)]


def skin(a):
    return (a[..., 3] > 0) & (a[..., 0] > 200) & (a[..., 1] > 120) & (a[..., 1] < 215) & (a[..., 2] < 180) & (a[..., 2] >= 95)    # (not his cap's gold)


rest_box = (56, 10, 70, 26)                    # the raised pair of hands in frame 0 (x0, y0, x1, y1)
s0 = skin(fr[0])
m = np.zeros_like(s0); x0, y0, x1, y1 = rest_box; m[y0:y1, x0:x1] = True
ys, xs = np.nonzero(s0 & m)
top = ys <= ys.min() + 3                       # the hands' top end, not the forearms
REST = [round(xs[top].mean()), round(ys[top].mean())]
pts = []
for i, a in enumerate(fr):
    new = skin(a) & ~s0
    new[:, :30] = False
    ys, xs = np.nonzero(new)
    if len(xs) < 6:
        pts.append(REST)
        continue
    top = ys <= ys.min() + 3                   # the hand: the lump's top end (it rises to a mouth)
    pts.append([round(xs[top].mean()), round(ys[top].mean())])
json.dump(pts, open(D / "fists.json", "w"))
print(REST, pts)
WALL = (233, 223, 204, 255)
g = Image.new("RGBA", (17 * 40, 34), WALL)
for i, a in enumerate(fr):
    im = Image.fromarray(a.astype(np.uint8)).crop((34, 4, 74, 38))
    g.alpha_composite(im, (i * 40, 0))
g = g.resize((g.width * 4, g.height * 4), Image.NEAREST)
d = ImageDraw.Draw(g)
for i, (x, y) in enumerate(pts):
    cx, cy = (i * 40 + x - 34) * 4 + 2, (y - 4) * 4 + 2
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), outline=(0, 200, 0), width=2)
g.save(D / "fists-grid.png")
