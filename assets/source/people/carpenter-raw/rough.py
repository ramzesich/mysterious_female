"""The carpenter's roughs: the open wall in the game's own picture (opening-rough.png), he and the loose panel on clear (hold-rough.png), composed."""
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parent
bg = Image.open(R / "place.png").convert("RGB"); X0, Y0 = 5472, 396          # (the shot's left and top in the world)
PX, PY, PW, PH = 5584, 458, 32, 48                                              # the panel: two of the wall's own widths
rnd = Image.new("RGB", (64, 64)); ox, oy = PX - 16, PY - 8
op = bg.crop((ox - X0, oy - Y0, ox - X0 + 64, oy - Y0 + 64)); wall = op.copy(); d = ImageDraw.Draw(op)
x, y = 16, 8
d.rectangle((x, y, x + PW - 1, y + PH - 1), fill="#2e222f")
d.rectangle((x + 1, y + 2, x + PW - 2, y + PH - 2), fill="#45293f")
for bx in (x + 6, x + 22): d.rectangle((bx, y + 1, bx + 4, y + PH - 2), fill="#9e6b4a"); d.line((bx, y + 1, bx, y + PH - 2), fill="#cd8d60"); d.line((bx + 4, y + 1, bx + 4, y + PH - 2), fill="#6d4335")
d.rectangle((x + 1, y + 21, x + PW - 2, y + 25), fill="#8a5a41"); d.line((x + 1, y + 21, x + PW - 2, y + 21), fill="#cd8d60")
op.save(R / "opening-rough.png"); wall.save(R / "wall.png")
pan = Image.new("RGBA", (PW, PH)); pan.paste(bg.crop((PX - X0, PY - Y0, PX - X0 + PW, PY - Y0 + PH)), (0, 0)); d = ImageDraw.Draw(pan)
d.rectangle((0, 0, PW - 1, PH - 1), outline="#5a2d2a"); d.line((1, 1, PW - 2, 1), fill="#d98a6c"); d.line((1, 1, 1, PH - 2), fill="#d98a6c")
for sx in (3, PW - 4):
    for sy in (4, PH - 5): d.point((sx, sy), "#f2d08a")
pan.save(R / "panel-rough.png")
h = Image.new("RGBA", (96, 96)); h.alpha_composite(pan, (42, 28))
m = Image.open(R / "rotations/north-east.png").convert("RGBA"); bb = m.getchannel("A").getbbox(); h.alpha_composite(m, (30 - (bb[0] + bb[2]) // 2, 90 - bb[3]))
h.save(R / "hold-rough.png")
s = bg.copy(); s.paste(op, (ox - X0, oy - Y0)); s.paste(h, (5572 - 30 - X0, 520 - 90 - Y0), h); s.crop((0, 20, 240, 180)).resize((960, 640), 0).save(R / "rough.png")
