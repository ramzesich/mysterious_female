"""Teppanyaki redrawn (12BO) with its six new people, in place: teppan-preview.png (the whole room, then each grill close)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "docs/part-11-round-3/deck12")]
import numpy as np
import build_teppanyaki as bt, teppan_rough as tr
from build_atrium import washed
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22); G = np.array((0, 200, 60)); RAW = R / "assets/source/people/teppan-raw"
def parts(side):
    a = np.array(Image.open(RAW / f"still-{side}.png").convert("RGB")); m = np.abs(a.astype(int) - G).sum(-1) > 12
    def p(f): k = np.zeros_like(m); Y, X = np.mgrid[:128, :176]; k = f(X, Y); return Image.fromarray(np.dstack((a, np.where(m & k, 255, 0).astype(np.uint8))))
    chef = p(lambda X, Y: (X > 64) & (X < 112) & (Y < 93)); l = p(lambda X, Y: (X < 40) | (X < 60) & (Y < 95)); r = p(lambda X, Y: (X > 134) | (X > 116) & (Y < 95)); return chef, l, r
def scene(k=0.12):
    w = lambda q: washed(q, k) if k else q; im = tr.now.copy(); ed = im.copy(); im.paste(w(Image.fromarray(bt.room()).convert("RGBA")), (10, 8)); d = ImageDraw.Draw(im); d.rectangle((10, 136, 585, 139), fill=(196, 186, 168)); d.rectangle((10, 136, 585, 136), fill=(222, 214, 198)); [d.rectangle((x, 136, x, 139), fill=(168, 158, 142)) for x in range(10, 586, 8)]
    fr = im.copy()
    for c, side in zip(bt.GRILLS, ("left", "right")):
        chef, l, r = parts(side); dy = 2; im.alpha_composite(w(chef), (10 + c - 88, 8 + dy)); im.paste(fr.crop((10 + c - 45, 8 + 94, 10 + c + 47, 136)), (10 + c - 45, 8 + 94)); im.alpha_composite(w(l), (10 + c - 88, 8)); im.alpha_composite(w(r), (10 + c - 88, 8))
    tr.stand(im, w(tr.piece("bamboo-box")), 528)
    for p, q in ((0, 17), (579, 596)): im.paste(ed.crop((p, 0, q, 148)), (p, 0))
    im.alpha_composite(Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)), (10 + 262 - 42, 137 - 84)); return im
if __name__ == "__main__":
    im = scene().convert("RGB"); o = Image.new("RGB", (1788, 30 + 444 + 34 + 560), "white"); d = ImageDraw.Draw(o); d.text((6, 2), "12BQ   Teppanyaki with its six new people, washed 12% as the Sushi Bar", "black", F); o.paste(im.resize((1788, 444), 0), (0, 28))
    for i, c in enumerate(bt.GRILLS): d.text((6 + i * 896, 478), ("the left grill", "the right grill")[i], "black", F); o.paste(im.crop((10 + c - 89, 8 + 34, 10 + c + 89, 144)).resize((890, 550 * 102 // 110), 0).crop((0, 0, 890, 510)), (i * 896, 508))
    o.save(OUT / "teppan-preview.png")
