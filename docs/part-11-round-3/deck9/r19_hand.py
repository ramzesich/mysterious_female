"""The arm taking the pillows, at each door, frame by frame (r19-hand.png, 5x)."""
from PIL import Image
import r18_scene as r
s = Image.new("RGB", (6 * 92, 3 * 92), (20, 20, 28))
for j, m in enumerate(r.marks):
    for i, q in enumerate((260, 400, 580, 760, 860, 960)):
        f = r.frame(m[1] + q); c = m[3] - r.XO - max(0, round(m[3] + r.STOP + r.HER - r.XO - 220)); s.paste(f.crop((c - 30, 40, c + 60, 130)), (i * 92, j * 92))
s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(r.HERE / "r19-hand.png")
