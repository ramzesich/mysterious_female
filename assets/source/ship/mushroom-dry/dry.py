import json, sys
from PIL import Image
import numpy as np
from scipy import ndimage

def is_water(p):
    r, g, b, a = p
    return a > 0 and (b > r + 40 or (g > r + 40 and b > r + 20))

def dry(img):
    """The fountain's water taken off the mushroom: every water pixel out; where one lay inside the cap's underside (a
    non-water pixel either side of it on its row, within the cap's rows), the colour beside it; then whatever is no
    longer joined to the mushroom goes."""
    a = np.array(img.convert("RGBA")).astype(int)
    h, w = a.shape[:2]
    water = np.array([[is_water(a[y, x]) for x in range(w)] for y in range(h)])
    out = a.copy()
    cap_rows = 27
    for y in range(h):
        for x in range(w):
            if not water[y, x]:
                continue
            out[y, x] = 0
            if y < cap_rows:
                left = next((a[y, i] for i in range(x - 1, -1, -1) if a[y, i][3] and not water[y, i]), None)
                right = next((a[y, i] for i in range(x + 1, w) if a[y, i][3] and not water[y, i]), None)
                if left is not None and right is not None:
                    out[y, x] = left
    lab, n = ndimage.label(out[..., 3] > 0)
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    keep = 1 + int(np.argmax(sizes))
    out[lab != keep] = 0
    return Image.fromarray(out.astype("uint8"))

if __name__ == "__main__":
    A = json.load(open('assets/ship/ship.json')); sheet = Image.open('assets/ship/ship.png').convert('RGBA')
    fr = A['frames']
    f = fr['mushroom-fountain']['frame']; im = sheet.crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h']))
    d = dry(im)
    S = 6; out = sys.argv[1]
    o = Image.new("RGBA", (im.width * S * 2 + 12, im.height * S), (200, 200, 200, 255))
    for i, x in enumerate((im, d)):
        g = Image.new('RGBA', x.size, (200, 200, 200, 255)); g.alpha_composite(x)
        o.paste(g.resize((x.width * S, x.height * S), Image.NEAREST), (i * (x.width * S + 12), 0))
    o.save(out + "/dry-pair.png"); d.save(out + "/dry.png")
