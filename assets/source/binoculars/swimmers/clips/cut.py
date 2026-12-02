"""The swimmers' clips cut out of their flat sea set; stray specks away from the figure dropped (not the splasher's drops);
the blonde's head-shake frames (13 to 15) left out; then the whole view on one clock, a GIF."""
import math
import numpy as np
from PIL import Image
from scipy import ndimage
SEA = np.array([150, 205, 238])
def cut(path, keep_drops=False):
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    d = np.abs(a[..., :3].astype(int) - SEA).sum(2)
    a[d <= 12, 3] = 0
    if not keep_drops:
        m = a[..., 3] > 0
        lab, n = ndimage.label(m, structure=np.ones((3, 3)))
        if n > 1:
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            big = 1 + int(np.argmax(sizes))
            near = ndimage.binary_dilation(lab == big, iterations=2)
            for k in range(1, n + 1):
                if k != big and sizes[k - 1] < 6 and not (near & (lab == k)).any(): a[lab == k, 3] = 0
    return Image.fromarray(a)
CLIPS = {   # name: (folder, frame order, fps, hold s between rounds, drops kept)
    "bearded": ("wave-bearded2", list(range(8)), 5, 0.0, False),
    "woman": ("wave-woman", list(range(8)), 5, 0.0, False),
    "man": ("dunk-man", list(range(16)), 8, 2.5, False),
    "blonde": ("dunk-blonde", list(range(13)) + [3, 2, 1], 8, 3.2, False),
    "grey": ("splash-grey2", list(range(8)), 8, 1.4, True),
}
frames = {k: [cut(f"{f}/{i}.png", drops) for i in order] for k, (f, order, *_ , drops) in CLIPS.items()}
for k, fr in frames.items():
    strip = Image.new("RGBA", (48 * len(fr), 48))
    for i, f in enumerate(fr): strip.alpha_composite(f, (48 * i, 0))
    strip.save(f"cut-{k}.png")
bg = Image.open(r"C:/Users/ramze/AppData/Local/Temp/d6i/shore/morsow-bg6.png").convert("RGBA")
PLACE = {"bearded": (212, 184), "woman": (268, 190), "man": (318, 180), "blonde": (362, 194), "grey": (410, 186)}
OFF = {"bearded": 0.0, "woman": 0.7, "man": 1.1, "blonde": 0.3, "grey": 2.0}
foot = {k: fr[0].getbbox()[3] for k, fr in frames.items()}
mask = Image.new("L", (480, 270), 0); m = mask.load()
for cx in (240 - 96, 240 + 96):
    for yy in range(-118, 118):
        hw = math.floor(math.sqrt(118 * 118 - (yy + 0.5) ** 2))
        for xx in range(cx - hw, cx + hw): m[xx, 135 + yy] = 255
out = []
for n in range(80):
    t = n * 0.1
    pic = bg.copy()
    for k, fr in frames.items():
        _, _, fps, hold, _ = CLIPS[k]
        per = len(fr) / fps + hold
        u = ((t + OFF[k]) % per) * fps
        i = int(u) if u < len(fr) else 0
        x, w = PLACE[k]
        pic.alpha_composite(fr[i], (x - 24, w - foot[k] + 4))
    sx = round(2 * math.sin(t * 2 * math.pi / 5)); sy = round(1 * math.sin(t * 2 * math.pi / 3.7))
    v = Image.new("RGB", (480, 270)); v.paste(pic.crop((60 + sx, 25 + sy, 540 + sx, 295 + sy)).convert("RGB"), (0, 0), mask)
    out.append(v.resize((960, 540), Image.NEAREST))
out[0].save("swimmers-view.gif", save_all=True, append_images=out[1:], duration=100, loop=0)
# close: the five, enlarged
cl = [o.crop((360, 300, 900, 420)).resize((1080, 240), Image.NEAREST) for o in out]
cl[0].save("swimmers-close.gif", save_all=True, append_images=cl[1:], duration=100, loop=0)
print("ok", {k: len(v) for k, v in frames.items()})
