"""The poses set back on their approved standing picture's own colours (nearest, the alpha snapped): python colours.py [pose|rail] -> <kind>-<label>.png; tries/colours-<kind>.png before and after."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
K = sys.argv[1] if len(sys.argv) > 1 else "pose"; H = Path(__file__).resolve().parent; S = 5; f = ImageFont.load_default(18)
o = Image.new("RGB", (3 * 3 * 66 * S, 82 * S), (176, 212, 232)); g = ImageDraw.Draw(o); n = 0
for l in ("12AB", "12AC", "12AD"):
    st = Image.open(H / f"sets/{l}-east.png").convert("RGBA"); pal = {p[:3] for p in st.get_flattened_data() if p[3] > 127}
    for d in ("south", "north", "west"): pal |= {p[:3] for p in Image.open(H / f"tries/{l}-{d}.png").convert("RGBA").get_flattened_data() if p[3] > 127}
    src = Image.open(H / f"tries/{K}-{l}.png").convert("RGBA"); out = Image.new("RGBA", src.size); far = 0
    for y in range(src.height):
        for x in range(src.width):
            p = src.getpixel((x, y))
            if p[3] < 128: continue
            q = min(pal, key=lambda c: 2 * (c[0] - p[0]) ** 2 + 4 * (c[1] - p[1]) ** 2 + 3 * (c[2] - p[2]) ** 2)
            far = max(far, sum(abs(a - b) for a, b in zip(p, q))); out.putpixel((x, y), (*q, 255))
    if l == "12AD" and K == "pose": out.putpixel((30, 71), (63, 83, 112, 255))     # (her shoe's shade: the nearest approved colour was her top's teal)
    out.save(H / f"{K}-{l}.png"); print(l, "approved colours", len(pal), "farthest move", far)
    for t, m in (("standing", st), ("as generated", src), ("its own colours", out)):
        m = m.crop((14, 0, 80, 80)).resize((66 * S, 80 * S), Image.NEAREST); o.paste(m, (n * 66 * S, 0), m); g.text((n * 66 * S + 6, 4), f"{l} {t}", fill=(150, 0, 0), font=f); n += 1
o.save(H / f"tries/colours-{K}.png")
