from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy import ndimage
a = np.array(Image.open('t3b-keyed.png'))
b = a.copy()
# 1. the detached specks: every piece but the toy and the lower feathers
lab, n = ndimage.label(b[..., 3] > 0, structure=np.ones((3, 3)))
sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
for i, s in enumerate(sizes, 1):
    if s < 50: b[lab == i] = 0
# the key's greenish leftovers to the feathers' grey
g = (b[..., 3] > 0) & (b[..., 1].astype(int) > b[..., 0].astype(int) + 6)
b[g & (b[..., :3].mean(2) >= 100), :3] = (186, 181, 182)
b[g & (b[..., :3].mean(2) < 100), :3] = (24, 20, 21)
# 2. the stem from the top tuft down into the lower feathers, 2 px, shaded like the tuft's own stem
MID, LIT = (212, 203, 205), (227, 220, 219)
for y in range(76, 81):
    for x, c in ((75, MID), (76, LIT)):
        if b[y, x, 3] == 0 or (y, x) == (80, 76): b[y, x] = (*c, 255)
lab, n = ndimage.label(b[..., 3] > 0, structure=np.ones((3, 3)))
print('pieces now', n, 'greenish fixed', int(g.sum()))
Image.fromarray(b).save('t3c-keyed.png')
F = ImageFont.truetype('arial.ttf', 20)
S = 8; box = (58, 50, 118, 114)
sh = Image.new('RGB', (2 * (box[2]-box[0]) * S + 90, (box[3]-box[1]) * S + 50), (28, 30, 38)); d = ImageDraw.Draw(sh)
for k, (im, t) in enumerate(((a, 'before'), (b, 'after'))):
    c = Image.fromarray(im).crop(box); c = c.resize((c.width*S, c.height*S), Image.NEAREST)
    x = 30 + k * (c.width + 30); sh.paste(c, (x, 40), c); d.text((x, 10), t, fill=(255, 230, 150), font=F)
sh.save('feathers-mend-x8.png')
