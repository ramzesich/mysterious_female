"""Try 3's stick toned from copper to the photo's pale wood (3b): its orange pixels to hue 0.095, saturation x0.62.
Run in the folder with t3-keyed.png (try 3 with its green ground taken out); writes t3b-keyed.png, which mend.py reads."""
from PIL import Image
import numpy as np, colorsys
a = np.array(Image.open('t3-keyed.png')).astype(float); b = a.copy()
for y in range(a.shape[0]):
    for x in range(a.shape[1]):
        if a[y, x, 3] > 0:
            h, s, v = colorsys.rgb_to_hsv(*(a[y, x, :3] / 255))
            if 0.03 < h < 0.12 and s > 0.35:
                r, g, bb = colorsys.hsv_to_rgb(0.095, s * 0.62, min(1, v * 1.02)); b[y, x, :3] = [r * 255, g * 255, bb * 255]
Image.fromarray(b.astype(np.uint8)).save('t3b-keyed.png')
