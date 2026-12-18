"""The master's trade, frame by frame, in place (the tangerine is the game's own, laid on his palm or in his fist there): sushi-trade.png"""
import sushi_loops as L
from PIL import Image, ImageDraw
rows = (("take: the sushi away under the case, his open palm out", "take"), ("give: up again with Bumbot's flamingo on his palm", "give"), ("catch: a thrown tangerine", "catch"))
o = Image.new("RGB", (9 * 204 + 4, 3 * 222), "white"); d = ImageDraw.Draw(o)
for j, (t, n) in enumerate(rows):
    d.text((4, j * 222 + 1), t, "black", L.F)
    for i, q in enumerate(L.m[n]):
        im = L.base.copy(); im.alpha_composite(q.transpose(Image.FLIP_LEFT_RIGHT), (162, 46))
        for x, y, ww, h in ((159, 88, 67, 10), (128, 98, 128, 30)): im.paste(L.base.crop((10 + x, 8 + y, 10 + x + ww, 8 + y + h)), (10 + x, 8 + y))
        o.paste(im.convert("RGB").crop((158, 58, 225, 123)).resize((201, 195), 0), (4 + i * 204, j * 222 + 22))
o.save(L.OUT / "sushi-trade.png")
