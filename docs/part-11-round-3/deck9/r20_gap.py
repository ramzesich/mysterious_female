"""Between her and the trolley, read back out of the GIF itself, 20 frames running of a push (r20-gap.png, 4x); and the trolley and
the gap measured: the same pixels in every frame of every push."""
import math
from PIL import Image
import r18_scene as r
g = Image.open(r.HERE / "r18-scene.gif"); frames, t = [], 0
for k in range(g.n_frames):
    g.seek(k); frames.append((t, g.convert("RGB").resize((480, 172), Image.NEAREST))); t += g.info["duration"]
print(len(frames), "frames,", t, "ms")
def spot(T): c = math.floor(r.state(T)[0]); return c - r.XO - max(0, round(c + r.HER - r.XO - 220))
s = Image.new("RGB", (10 * 74, 2 * 94), (20, 20, 28)); i = 0
for T, f in frames:
    if 5600 <= T and i < 20: x = spot(T) - 24; s.paste(f.crop((x, 64, x + 72, 156)), (i % 10 * 74, i // 10 * 94)); i += 1
s.resize((s.width * 3, s.height * 3), Image.NEAREST).save(r.HERE / "r20-gap.png")
# The trolley's own solid pixels, its near side and all the way to her hands and his: in every frame of the three pushes.
solid = [(x, y) for x in range(8, 30) for y in range(r.troll.height) if r.troll.getpixel((x, y))[3] == 255]
bad = n = 0
for T in range(0, int(r.FREE), 70):
    if not r.state(T)[3]: continue
    f = r.frame(T); x = spot(T) - 21; n += 1
    bad += sum(f.getpixel((x + a, r.FY - r.troll.height + b)) != r.troll.getpixel((a, b))[:3] for a, b in solid)
print(n, "frames of pushing,", len(solid), "solid pixels of the trolley,", bad, "ever different")
