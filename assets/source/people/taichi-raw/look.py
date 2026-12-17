"""The three beside her and the birdwatcher, on one floor line: python look.py -> tries/looks.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; P = H.parent; R = H.parents[3]
her = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
row = [("her", her), ("birdwatcher", Image.open(P / "birdwatcher/stand.png").convert("RGBA"))]
for l in ("12AB", "12AC", "12AD"):
    for d in ("south", "east", "north"): row.append((f"{l} {d}", Image.open(H / f"tries/{l}-{d}.png").convert("RGBA")))
S = 4; f = ImageFont.load_default(16); W = 50
o = Image.new("RGB", (W * 6 * S, 2 * 84 * S), (176, 212, 232)); g = ImageDraw.Draw(o)
for i, (t, m) in enumerate(row):
    b = m.getbbox(); c = m.crop(b); print(t, "tall", c.height, "wide", c.width)
    x, y = (i % 6) * W * S, (i // 6) * 84 * S
    c = c.resize((c.width * S, c.height * S), Image.NEAREST); o.paste(c, (x + (W * S - c.width) // 2, y + 80 * S - c.height), c)
    g.line((x, y + 80 * S, x + W * S, y + 80 * S), fill=(90, 70, 60)); g.text((x + 4, y + 4), t, fill=(150, 0, 0), font=f)
o.save(H / "tries/looks.png")
