"""Do her feet slide? Her walk and her flurry laid along the floor, each frame's feet: a planted foot stays in its columns. Into pt7-feet.png."""
from PIL import Image
import pt7_vr as v
rows = []
t, frames = 0.4, []
while t < v.HOP + v.FLUR - 0.02:
    f = Image.new("RGBA", v.BASE.size, (29, 31, 58, 255))
    v.girl(f, t, 1)
    frames.append(f.crop((230, v.FLOOR - 14, 350, v.FLOOR + 2)))
    t += 1 / 18
o = Image.new("RGB", (120 * 4 * 2 + 10, 16 * 4 * ((len(frames) + 1) // 2)), "white")
h = (len(frames) + 1) // 2
for i, f in enumerate(frames):
    o.paste(f.convert("RGB").resize((480, 64), 0), (i // h * 490, i % h * 64))
o.save(v.HERE / "pt7-feet.png")
print(len(frames), o.size)
