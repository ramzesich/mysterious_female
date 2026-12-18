"""Her approved front and the cheer's tries on one floor line beside Bumbusik: python poses.py -> tries/poses.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; R = H.parents[3]; S = 6; f = ImageFont.load_default(20)
L = [("Bumbusik", Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)))] + [(p.stem, Image.open(p).convert("RGBA")) for p in [H / "sets/front.png", *sorted((H / "tries").glob("cheer-*.png")), *[q for q in [H / "cheer.png"] if q.exists()]]]
o = Image.new("RGB", (60 * S * len(L), 92 * S), (233, 223, 204)); d = ImageDraw.Draw(o)
for i, (t, m) in enumerate(L):
    b = m.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox(); c = m.crop(b); print(t, b, c.size); c = c.resize((c.width * S, c.height * S), 0)
    o.paste(c, (i * 60 * S + (60 * S - c.width) // 2, 88 * S - c.height), c); d.text((i * 60 * S + 8, 4), t, fill=(150, 0, 0), font=f)
d.line((0, 88 * S, o.width, 88 * S), fill=(90, 70, 60)); o.save(H / "tries/poses.png")
