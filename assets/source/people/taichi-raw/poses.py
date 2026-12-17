"""Each one standing and in the pose, on one floor line beside her: python poses.py -> tries/poses.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; R = H.parents[3]; S = 5; f = ImageFont.load_default(18)
row = [("her", Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)))]
for l in ("12AB", "12AC", "12AD"): row += [(f"{l} standing", Image.open(H / f"sets/{l}-east.png").convert("RGBA")), (f"{l} the pose", Image.open(H / f"tries/pose-{l}.png").convert("RGBA"))]
W = [40, 46, 70, 46, 70, 46, 70]; o = Image.new("RGB", (sum(W) * S, 82 * S), (176, 212, 232)); g = ImageDraw.Draw(o); x = 0
for (t, m), w in zip(row, W):
    a = m.getchannel("A").point(lambda v: 255 if v > 127 else 0); b = a.getbbox(); c = m.crop(b); print(t, m.size, "box", b, "size", c.size)
    c = c.resize((c.width * S, c.height * S), Image.NEAREST); o.paste(c, (x * S + (w * S - c.width) // 2, 76 * S - c.height), c)
    g.text((x * S + 6, 6), t, fill=(150, 0, 0), font=f); x += w
g.line((0, 76 * S, o.width, 76 * S), fill=(90, 70, 60)); o.save(H / "tries/poses.png")
