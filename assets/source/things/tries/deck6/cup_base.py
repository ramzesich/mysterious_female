"""The rolling cup's base (11, the user, 2026-12-02: "The previous idea looked better, it just had two issues": "It's not
actually rolling, it is sliding. It is also a bit deformed"). From the chosen try (`cup2.png`): its straw taken out whole (its red and
white stripes, filled with the lid's ring a quarter turn round), then its cleaner right half mirrored
onto its left (its left edge had dents and gaps in the outline): `cup-base.png`; the straw is drawn back by rule at each
angle as it rolls (deck6_preview.py's `cup_at`).    python cup_base.py"""
from PIL import Image

im = Image.open("cup2.png").convert("RGBA")
im = im.crop(im.getbbox())                 # 16 x 18
w, h = im.size
px = im.load()


def red(c):
    return c[3] and c[0] > 150 and c[1] < 110


# The whole straw out, its white stripes too (the user, 2026-12-02: "Is there a white straw that doesn't move, and a red
# dotted line that moves? That was not my meaning"): its strip and its dark edges, columns 6 to 9 inside the rim down to the hole (row 7), filled
# with the lid's own ring as it is a quarter turn round the hole (the lid is the same all round but for the straw).
src = im.copy()
sp = src.load()
cx, cy = 7.5, 8.0
for y in range(0, 8):
    for x in (6, 7, 8, 9):
        dx, dy = x - cx, y - cy
        if dx * dx + dy * dy > 6.4 ** 2:                  # (inside the rim only: its outline stays)
            continue
        rx, ry = round(cx - dy), round(cy + dx)          # (a quarter turn: up to the side)
        px[x, y] = sp[rx, ry]
# (Then, the user, 2026-12-02, circling it: the light strip the quarter turn left from the rim to the hole still read as
# the straw; and the straw's tip, a 2 px nub over the rim (rows 0, 1), stayed when it turned: "There's part of the straw still
# left on top, not moving". The rim closed there (no nub, its outline across, its inner shade). The lid's own pattern for that spot: its plain light inside the rim (rows 1, 2, 5, 6), its grey ring line
# across it (rows 3, 4, as at its sides), and the dark hole in the middle (rows 7, 8).)
for y, c in ((0, (0, 0, 0, 0)), (1, (65, 48, 35)), (2, (131, 122, 108)), (3, (169, 160, 144)), (4, (169, 160, 144)),
             (5, (223, 216, 204)), (6, (223, 216, 204)), (7, (107, 96, 84)), (8, (107, 96, 84))):
    for x in (7, 8):
        px[x, y] = c if len(c) == 4 else (*c, 255)
# the right half (columns 8..15) mirrored onto the left (7..0)
for y in range(h):
    for x in range(w // 2):
        px[x, y] = px[w - 1 - x, y]
im.save("cup-base.png")
print(im.size)
