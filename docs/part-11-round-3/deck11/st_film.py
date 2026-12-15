"""The wrong colour with their own clips over the salon, 12%: st-film.gif, st-film.png"""
import sys
import st_rough as R
from PIL import Image, ImageDraw, ImageFont
RAW = R.ROOT / "assets/source/people/wrongcolour-raw"
sys.path.insert(0, str(RAW))
import scene as C  # noqa: E402
if __name__ == "__main__":
    b = Image.open(RAW / "still/salon.png").convert("RGBA"); v = [float(t) for t in (RAW / "still/salon.txt").read_text().split()]
    at = (round(3214.5 - v[0]) - 46, round(R.F - v[1]) - 88); pics, marks, T = [], [], 0; S, Z = C.steps(), C.scrolled()
    for (s, ms), z in zip(S, Z):
        im = b.copy(); im.alpha_composite(R.washed(C.compose(s, z)), at); pics.append((im.convert("RGB").crop((30, 88, 190, 198)), ms)); marks.append((T, s)); T += ms
    big = [p.resize((800, 550), 0) for p, _ in pics]
    big[0].save(R.OUT / "st-film.gif", save_all=True, append_images=big[1:], duration=[m for _, m in pics], loop=0)
    f = ImageFont.truetype("arialbd.ttf", 16); n = len(pics); pick = [int(a) for a in sys.argv[1].split(",") if int(a) < n] if len(sys.argv) > 1 else range(0, n, max(1, n // 34))
    cells = []
    for i in pick:
        c = pics[i][0].resize((480, 330), 0); ImageDraw.Draw(c).text((6, 4), f"{marks[i][0] / 1000:.1f} s  #{i}", font=f, fill="#8a1f1f"); cells.append(c)
    o = Image.new("RGB", (484 * 5, 334 * -(-len(cells) // 5))); [o.paste(c, (k % 5 * 484, k // 5 * 334)) for k, c in enumerate(cells)]; o.save(R.OUT / "st-film.png"); print(n, "steps", T / 1000, "s", o.size)
