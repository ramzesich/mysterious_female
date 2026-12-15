"""The stylist and his client with her phone in the salon, 12%, at the forward mirror. st-place.png, st-place-view-N.png"""
import sys
import st_rough as R
from PIL import Image, ImageDraw, ImageFont
RAW = R.ROOT / "assets/source/people/wrongcolour-raw/still"
if __name__ == "__main__":
    b, v = R.base(); b.save(RAW / "salon.png"); (RAW / "salon.txt").write_text(f"{v[0]} {v[1]}"); f = ImageFont.truetype("arialbd.ttf", 22); o = Image.new("RGB", (1324, 480))
    for k, (n, name) in enumerate(((1, "11DQ"), (2, "11DR"))):
        im = b.copy(); im.alpha_composite(R.washed(Image.open(RAW / f"cut-{n}.png").convert("RGBA")), (round(3214.5 - v[0]) - 46, round(R.F - v[1]) - 88)); im = im.convert("RGB")
        im.resize((960, 540), 0).save(R.OUT / f"st-place-view-{name}.png")
        c = im.crop((36, 96, 146, 192)).resize((660, 576), 0).crop((0, 40, 660, 520)); ImageDraw.Draw(c).text((10, 8), name, font=f, fill="#8a1f1f"); o.paste(c, (k * 664, 0))
    o.save(R.OUT / "st-place.png")
