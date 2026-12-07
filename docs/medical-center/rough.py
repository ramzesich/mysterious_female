"""A flat rough of the Medical Center's room at the game's px, her beside its things (the Design session, 2026-12-07).
No art: flat shapes by rule, for the layout's approval and as the Implementation session's start for its redraw.
Run from the repo:  python docs/medical-center/rough.py docs/medical-center/rough.png
(it writes rough.png, enlarged three times with its labels, and rough-1x.png, the room at the game's px)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path.cwd()
W, H, FLOOR = 384, 144, 128            # the room's picture; her floor line 16 px over its foot, as the other rooms'
WALL, DADO, RAIL, FLOORC, INK = (236, 240, 232), (196, 214, 196), (160, 176, 168), (150, 164, 176), (62, 53, 70)
STEEL, WHITE, GLASS, RED, WOOD, BLUE = (176, 186, 196), (250, 250, 246), (206, 226, 232), (200, 60, 60), (186, 150, 110), (120, 160, 200)

im = Image.new("RGB", (W, H), WALL)
d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 5], fill=(214, 218, 210))                      # the ceiling's edge
d.rectangle([0, FLOOR - 44, W, FLOOR], fill=DADO)                    # the dado, as the corridor's
d.rectangle([0, FLOOR - 45, W, FLOOR - 44], fill=RAIL)
d.rectangle([0, FLOOR, W, H], fill=FLOORC)
for x in (150, 250):                                                 # tube lights
    d.rectangle([x, 6, x + 30, 8], fill=(255, 250, 200))


def box(x0, up, w, h, fill, outline=INK):
    """A flat piece: its left, how far its foot is over the floor, its width and height."""
    d.rectangle([x0, FLOOR - up - h, x0 + w - 1, FLOOR - up - 1], fill=fill, outline=outline)


# The door (the crew door's size: 30 x 74), at the room's 59.
box(44, 0, 30, 74, WHITE)
d.rectangle([49, FLOOR - 40, 51, FLOOR - 36], fill=STEEL)
# 1. The desk with its bell and its card; a swivel stool pushed under it (nobody at it).
box(92, 0, 46, 30, WOOD)
box(94, 30, 42, 3, (206, 172, 130))
d.pieslice([108, FLOOR - 40, 118, FLOOR - 30], 180, 360, fill=(230, 190, 60), outline=INK)   # the bell
d.rectangle([112, FLOOR - 42, 114, FLOOR - 40], fill=INK)
box(122, 33, 10, 7, WHITE)                                           # the card: RING FOR NURSE
# 2. The eye chart on the wall, its middle at her eyes' height.
box(152, 40, 20, 30, WHITE)
for i, (n, s) in enumerate(((1, 5), (2, 3), (3, 2), (4, 2), (5, 1), (6, 1))):
    y = FLOOR - 67 + i * 4 + (2 if i else 0)
    step = 18 // (n + 1)
    for k in range(n):
        cx = 153 + step * (k + 1)
        d.rectangle([cx - s // 2, y, cx - s // 2 + s - 1, y + min(s, 4) - 1], fill=INK)
# 3. The scale: a platform, a column, a dial at its top, the height rod up the wall beside it.
box(184, 0, 22, 4, STEEL)
box(201, 4, 4, 44, STEEL)
d.ellipse([195, FLOOR - 62, 211, FLOOR - 46], fill=WHITE, outline=INK)
d.line([203, FLOOR - 54, 207, FLOOR - 59], fill=RED)
box(212, 6, 3, 70, WHITE)                                            # the height rod
for up in range(10, 76, 6):
    d.line([212, FLOOR - up, 213, FLOOR - up], fill=INK)
# The examination couch behind a half-drawn curtain (background).
d.line([226, FLOOR - 92, 304, FLOOR - 92], fill=STEEL, width=2)      # the curtain's rail
box(232, 0, 68, 4, STEEL)                                            # the couch's base: legs
box(234, 4, 3, 18, STEEL), box(295, 4, 3, 18, STEEL)
box(230, 22, 72, 8, BLUE)                                            # its pad
box(288, 30, 14, 6, WHITE)                                           # its pillow
box(226, 6, 26, 86, (200, 220, 214), outline=(150, 176, 168))        # the curtain, drawn half way
for x in range(230, 252, 5):
    d.line([x, FLOOR - 91, x, FLOOR - 8], fill=(170, 196, 188))
# 4. The dispensary: a steel counter, the glass medicine cabinet on the wall over it, a red cross on its door.
box(316, 0, 52, 34, STEEL)
box(314, 34, 56, 3, WHITE)
box(320, 48, 44, 40, GLASS)
d.line([342, FLOOR - 88, 342, FLOOR - 48], fill=INK)
for up in (60, 74):
    d.line([321, FLOOR - up, 362, FLOOR - up], fill=INK)
    for x in range(324, 360, 5):
        if x not in (339, 344):
            d.rectangle([x, FLOOR - up - 6, x + 2, FLOOR - up - 1], fill=(230, 150, 60) if (x // 5) % 2 else WHITE, outline=None)
d.rectangle([330, FLOOR - 86, 334, FLOOR - 78], fill=RED), d.rectangle([328, FLOOR - 84, 336, FLOOR - 80], fill=RED)
# The strip of tablets on the counter's dispensing tray (only once he has asked).
box(334, 37, 14, 2, (210, 214, 220))                                  # the little tray
d.rectangle([337, FLOOR - 41, 345, FLOOR - 40], fill=(120, 200, 230), outline=None)
d.point([(338, FLOOR - 41), (341, FLOOR - 41), (344, FLOOR - 41)], fill=WHITE)

# Her, standing (her sheet's first cell, 84 px, feet on its bottom row), at the eye chart and at the counter.
her = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
for x, flip in ((182, True), (300, False)):
    f = her.transpose(Image.FLIP_LEFT_RIGHT) if flip else her
    im.paste(f, (x - 42, FLOOR - 84 + 1), f)

K = 3
big = im.resize((W * K, H * K), Image.NEAREST)
sheet = Image.new("RGB", (W * K, H * K + 54), (24, 24, 32))
sheet.paste(big, (0, 0))
dd = ImageDraw.Draw(sheet)
for x, text in ((59, "door"), (115, "1 bell (E)"), (162, "2 chart (E)"), (197, "3 scale (E)"), (266, "couch (background)"), (341, "4 strip (E, after\nhe has asked)")):
    dd.line([x * K, H * K, x * K, H * K + 8], fill=(255, 220, 80))
    dd.text((x * K - 3 * len(text.split(chr(10))[0]), H * K + 10), text, fill=(255, 255, 255))
out = Path(sys.argv[1])
sheet.save(out)
im.save(out.with_name(out.stem + "-1x.png"))
print(out, sheet.size)
