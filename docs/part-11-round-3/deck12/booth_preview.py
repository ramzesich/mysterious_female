"""Cagney's couple at dinner, their loops over the game's view at game speed: booth-preview.gif, booth-frames.png."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools")]
from build_atrium import washed
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent; P = R / "assets/source/people"; W, X, Y, STEP = 0.08, 254, 88, 70
bg = Image.open(OUT / "booth-bg.png").convert("RGBA"); load = lambda w, c: [washed(Image.open(P / f"cagneys_{w}/{c}/{k}.png").convert("RGBA"), W) for k in range(len(list((P / f"cagneys_{w}/{c}").glob("*.png"))))]
HERS = [("hold", 2600, 1), ("swirl", 0, 7), ("hold", 1800, 1), ("sip", 0, 8)]; HIS = [("cut", 0, 8), ("hold", 500, 1), ("bite", 0, 8), ("hold", 900, 1)]
F = {w: {c: load(w, c) for c in ("hold", *L)} for w, L in (("lady", ("swirl", "sip")), ("gent", ("cut", "bite")))}
def at(w, seq, t):
    ms = [h or len(F[w][c]) * 1000 / f for c, h, f in seq]; t %= sum(ms); k = 0
    while t >= ms[k]: t -= ms[k]; k += 1
    c, h, f = seq[k]; return F[w][c][0 if h else min(len(F[w][c]) - 1, int(t * f / 1000))], c
L = []
for t in range(0, 12600, STEP):
    im = bg.copy(); a, ca = at("lady", HERS, t); b, cb = at("gent", HIS, t); im.alpha_composite(a, (X + 8 - 21, Y + 8)); im.alpha_composite(b, (X + 46 - 3, Y + 8)); L.append((t, f"{ca} / {cb}", im.convert("RGB")))
G = [im.crop((X - 62, Y - 14, X + 130, Y + 98)).resize((960, 560), 0).quantize(160) for _, _, im in L]; G[0].save(OUT / "booth-preview.gif", save_all=True, append_images=G[1:], duration=STEP, loop=0, disposal=1)
o = Image.new("RGB", (5 * 386, 4 * 262), "white"); d = ImageDraw.Draw(o); f = ImageFont.truetype("arialbd.ttf", 15)
for k in range(20): t, n, im = L[round(k * (len(L) - 1) / 19)]; x, y = k % 5 * 386, k // 5 * 262; d.text((x + 4, y + 2), f"{t / 1000:.1f} s   {n}", "black", f); o.paste(im.crop((X, Y + 30, X + 127, Y + 98 + 10)).resize((381, 234), 0), (x, y + 22))
o.save(OUT / "booth-frames.png"); print(len(L))
