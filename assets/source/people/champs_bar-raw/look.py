"""Everyone beside Bumbusik on one floor line: python look.py <out> <file> ... (files under tries/ or here)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; R = H.parents[3]; S = 7; f = ImageFont.load_default(20); W = 50
L = [("Bumbusik", Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)))] + [(Path(a).stem, Image.open(H / a).convert("RGBA")) for a in sys.argv[2:]]
o = Image.new("RGB", (W * S * len(L), 76 * S), (225, 212, 190)); d = ImageDraw.Draw(o)
for i, (t, m) in enumerate(L):
    b = m.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox(); c = m.crop(b); print(t, b, c.size); c = c.resize((c.width * S, c.height * S), 0); o.paste(c, (i * W * S + 8, 72 * S - c.height), c); d.text((i * W * S + 8, 4), t, fill=(150, 0, 0), font=f)
d.line((0, 72 * S, o.width, 72 * S), fill=(90, 70, 60)); o.save(H / sys.argv[1])
