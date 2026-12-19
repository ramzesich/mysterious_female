"""The two in their place over the game's own picture of the casino without them (a preview; plan 7n's place 5): place.py <folder with fwd.png, fwd-bare.png, 151 to 166 m, the floor at row 150>."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from cut import H, croupier, lady, rgb, wheel
sys.path.append(str(H.parents[3] / "tools")); from build_atrium import washed                                                                # noqa: E402
FLOOR, MID = 150, 336
def scene(bare, L, C, W=None, k=0.2):
    b = bare.convert("RGB").copy()
    for im in (W, C, L):
        if im: p = washed(im, k); b.paste(p, (MID - 64, FLOOR - 88), p)
    return b
if __name__ == "__main__":
    T = Path(sys.argv[1]); now, bare = (Image.open(T / n).convert("RGB") for n in ("fwd.png", "fwd-bare.png")); a = rgb()
    R = [("7P  now", now), ("7Q  both made again, the table as it is", scene(bare, lady(a), croupier(a))), ("7R  as 7Q, with the wheel made again too", scene(bare, lady(a), croupier(a), wheel(a)))]
    F = ImageFont.truetype("arialbd.ttf", 20); Yl = (255, 214, 80); o = Image.new("RGB", (1230, 3 * 290), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(R): d.text((8, i * 290 + 4), t, font=F, fill=Yl); o.paste(im.crop((150, 64, 560, 152)).resize((1230, 264), 0), (0, i * 290 + 28))
    o.save(T / "stills.png"); o = Image.new("RGB", (3 * 520, 500), (14, 14, 20)); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(R): d.text((i * 520 + 6, 6), t, font=F, fill=Yl); o.paste(im.crop((287, 80, 373, 157)).resize((516, 462), 0), (i * 520, 34))
    o.save(T / "stills-close.png")
