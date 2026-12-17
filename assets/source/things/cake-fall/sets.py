"""The wedding cake's fall (the user, 2026-12-17: "make the cake spill look more real"): the clip's first picture (the cake leant over on its tray, as high over the floor as in her
hands) and a rough of its last one (the tiers broken on the floor). 96 x 80 on flat blue, the floor's top at row 76. start.png, rough.png."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; T = H.parent
BLUE, FLOOR = (64, 110, 200, 255), (40, 74, 150, 255)
FY = 76; X = 36        # the tray's middle
c = Image.open(T / "wedding-cake.png").convert("RGBA"); tray = Image.open(T / "tray-cake/sized/12T.png").convert("RGBA")
tier = {"top": c.crop((0, 0, 22, 12)), "mid": c.crop((0, 12, 22, 20)), "low": c.crop((0, 20, 22, 30))}
def ground():
    im = Image.new("RGBA", (96, 80), BLUE); ImageDraw.Draw(im).rectangle((0, FY, 95, 79), fill=FLOOR); return im
s = ground(); by = FY - 31                                  # (the tray's foot, 31 px up, as she carries it)
s.alpha_composite(tray, (X - 15, by - 7)); foot = by - 5
for n, dx, y in (("low", 0, foot - 10), ("mid", 3, foot - 18), ("top", 7, foot - 30)): s.alpha_composite(tier[n], (X - 11 + dx, y))
s.save(H / "start.png")
r = ground(); d = ImageDraw.Draw(r); cream, shade = (239, 231, 216, 255), (214, 200, 172, 255)
for x, w, h in ((30, 44, 5), (26, 12, 3), (70, 16, 4)): d.ellipse((x, FY - h, x + w, FY + h - 2), fill=shade); d.ellipse((x, FY - h, x + w, FY + h - 4), fill=cream)
d.rectangle((0, FY, 95, 79), fill=FLOOR)
def lay(im, x, turn):
    im = im.crop(im.getbbox()).rotate(turn, Image.NEAREST, expand=True); im = im.crop(im.getbbox()); r.alpha_composite(im, (x, FY - im.height))
lay(tray, 6, 0); lay(tier["low"], 32, -14); lay(tier["mid"], 50, -75); lay(tier["top"], 66, 160)
r.save(H / "rough.png")
o = Image.new("RGBA", (96 * 12 + 10, 480), "white"); [o.paste(i.resize((576, 480), 0), (k * 586, 0)) for k, i in enumerate((s, r))]; o.save(H / "sets.png")
