"""42's map, the second rough (the user, 2026-11-30: "The left and center parts of the map look like gibberish"): the
tourist's folded ship brochure in three panels, each one thing that reads at its size, no lines standing for text.
Left: the ship in profile, bow forward (left, as the game has it), its deck 6 a yellow band. Middle: deck 6 seen from
above, bow up, its rooms as blocks, the Library yellow with a red ring. Right: the Library's bookcase from the game's own
pixels (deck 6, 189.4 m), the book that opens the nook circled in red. Labels in a 3 x 5 pixel letter: DECK 6, LIBRARY.
For a redraw that keeps every shape."""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
LIB = Path(r"C:/Users/ramze/AppData/Local/Temp/deck4/bumbusik-playtest/walk/lib.png")
W, H = 128, 92
PAPER, FOLD, EDGE = (240, 232, 210), (214, 202, 176), (150, 136, 110)
INK, NAVY, SEA, WIN = (52, 84, 140), (36, 46, 84), (150, 190, 222), (90, 130, 190)
YEL, RED, WHITE, GREY = (232, 196, 96), (206, 40, 44), (252, 250, 244), (170, 176, 190)

FONT = {
    "D": ["110", "101", "101", "101", "110"], "E": ["111", "100", "110", "100", "111"],
    "C": ["011", "100", "100", "100", "011"], "K": ["101", "110", "100", "110", "101"],
    "6": ["011", "100", "111", "101", "111"], "L": ["100", "100", "100", "100", "111"],
    "I": ["111", "010", "010", "010", "111"], "B": ["110", "101", "110", "101", "110"],
    "R": ["110", "101", "110", "101", "101"], "A": ["010", "101", "111", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], " ": ["000"] * 5,
}


def text(d, x, y, s, fill):
    for ch in s:
        for r, row in enumerate(FONT[ch]):
            for c, v in enumerate(row):
                if v == "1":
                    d.point((x + c, y + r), fill=fill)
        x += 4


def width(s):
    return len(s) * 4 - 1


im = Image.new("RGBA", (W, H), PAPER + (255,))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, W - 1, H - 1), outline=EDGE)
for x in (42, 85):
    d.line((x, 1, x, H - 2), fill=FOLD)

# Left panel: the ship in profile on the sea, bow left.
text(d, 21 - width("DECK 6") // 2, 8, "DECK 6", INK)
y0 = 30
d.polygon([(4, y0 + 22), (38, y0 + 22), (38, y0 + 30), (12, y0 + 30)], fill=NAVY)           # hull, bow raked forward
d.rectangle((9, y0 + 8, 36, y0 + 21), fill=WHITE, outline=GREY)                            # superstructure
d.rectangle((13, y0 + 2, 32, y0 + 7), fill=WHITE, outline=GREY)
for yy in (y0 + 11, y0 + 15, y0 + 19):
    for xx in range(11, 35, 3):
        d.point((xx, yy), fill=WIN)
d.rectangle((10, y0 + 13, 35, y0 + 16), fill=YEL)                                          # deck 6
for xx in range(11, 35, 3):
    d.point((xx, y0 + 15), fill=WIN)
d.rectangle((26, y0 - 4, 30, y0 + 1), fill=(60, 120, 190))                                 # funnel
d.rectangle((26, y0 - 4, 30, y0 - 3), fill=NAVY)
d.rectangle((2, y0 + 29, 40, y0 + 33), fill=SEA)
d.line((3, y0 + 31, 8, y0 + 31), fill=WHITE)
d.line((30, y0 + 32, 36, y0 + 32), fill=WHITE)
# an arrow from deck 6 to the next panel
d.line((36, y0 + 14, 40, y0 + 14), fill=RED)
d.point((39, y0 + 13), fill=RED); d.point((39, y0 + 15), fill=RED)

# Middle panel: deck 6 from above, bow up.
cx, top, bot = 63, 10, 84
hw = 12
d.polygon([(cx, top), (cx + hw, top + 16), (cx + hw, bot - 4), (cx + hw - 4, bot), (cx - hw + 4, bot), (cx - hw, bot - 4),
           (cx - hw, top + 16)], fill=WHITE, outline=INK)
rooms = [(top + 18, top + 28), (top + 30, top + 42), (top + 44, top + 54), (top + 56, top + 66)]
for a, b in rooms:
    d.rectangle((cx - hw + 2, a, cx - 2, b), outline=INK)
    d.rectangle((cx + 2, a, cx + hw - 2, b), outline=INK)
d.line((cx, top + 18, cx, top + 66), fill=GREY)
lib = (cx + 2, top + 56, cx + hw - 2, top + 66)                                             # the Library, aft
d.rectangle(lib, fill=YEL, outline=INK)
mx, my = (lib[0] + lib[2]) // 2, (lib[1] + lib[3]) // 2
d.ellipse((mx - 4, my - 4, mx + 4, my + 4), outline=RED)

# Right panel: the bookcase from the game, framed, LIBRARY under it.
lib_pic = Image.open(LIB).convert("RGBA").crop((228, 98, 292, 163))
fx, fy = 90, 10
d.rectangle((fx - 2, fy - 2, fx + 34 + 1, fy + 64 + 1), fill=(90, 70, 60))
im.alpha_composite(lib_pic.crop((26, 0, 60, 64)), (fx, fy))
bx, by = fx + 13, fy + 17
d.ellipse((bx - 7, by - 9, bx + 7, by + 9), outline=RED)
d.ellipse((bx - 8, by - 8, bx + 8, by + 10), outline=RED)
text(d, 106 - width("LIBRARY") // 2, 80, "LIBRARY", INK)

im.save(HERE / "rough2.png")
im.resize((W * 4, H * 4), Image.NEAREST).save(HERE / "rough2-x4.png")
print(HERE / "rough2-x4.png")
