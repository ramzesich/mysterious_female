"""Her scrolling close up, before and now: st-phone.gif, st-phone.png"""
import sys
import st_rough as R
from PIL import Image, ImageDraw, ImageFont
RAW = R.ROOT / "assets/source/people/wrongcolour-raw"; sys.path.insert(0, str(RAW))
import scene as C  # noqa: E402
b = Image.open(RAW / "still/salon.png").convert("RGBA"); v = [float(t) for t in (RAW / "still/salon.txt").read_text().split()]
at = (round(3214.5 - v[0]) - 46, round(R.F - v[1]) - 88); f = ImageFont.truetype("arialbd.ttf", 16); F = []
for i in range(16):
    two = []
    for n, im in (("before", C.at128("scroll-1", i + 1)), ("now", C.screen(C.at128("scroll-1", C.FLICKS[i][0]), i))):
        p = b.copy(); p.alpha_composite(R.washed(im), at); c = p.convert("RGB").crop((at[0] + 26, at[1] + 30, at[0] + 70, at[1] + 70)).resize((528, 480), 0); ImageDraw.Draw(c).text((8, 6), n, font=f, fill="#8a1f1f"); two.append(c)
    o = Image.new("RGB", (1060, 480)); o.paste(two[0], (0, 0)); o.paste(two[1], (532, 0)); F.append(o)
F[0].save(R.OUT / "st-phone.gif", save_all=True, append_images=F[1:], duration=90, loop=0)
s = Image.new("RGB", (4 * 264, 2 * 240))
for k, i in enumerate((2, 3, 4, 5, 8, 9, 10, 11)):
    c = F[i].crop((532, 0, 1060, 480)).resize((264, 240), 0); s.paste(c, (k % 4 * 264, k // 4 * 240))
s.save(R.OUT / "st-phone.png")
