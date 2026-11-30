"""42's map, the rough (deck 4's fill, plan-the-rest §7f): the tourist's folded ship brochure, a deck plan on its left
panel, on its right a picture of the Library's bookcase from the game's own pixels (deck 6, 189.4 m), the odd book
that opens the nook circled in red pen. Drawn flat by rule, for a redraw that keeps every shape."""
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).parent
LIB = Path(r"C:/Users/ramze/AppData/Local/Temp/deck4/bumbusik-playtest/walk/lib.png")
W, H = 128, 92
PAPER, FOLD, INK, SEA, RED = (240, 232, 210), (214, 202, 176), (52, 84, 140), (150, 190, 222), (206, 40, 44)
im = Image.new("RGBA", (W, H), PAPER + (255,))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, W - 1, H - 1), outline=(150, 136, 110))
for x in (42, 85):
    d.line((x, 1, x, H - 2), fill=FOLD)
# Left panel: a ship in profile with its decks, and room blocks.
d.rectangle((4, 54, 38, 60), fill=SEA)
d.polygon([(5, 52), (38, 52), (35, 58), (8, 58)], outline=INK)
for y in (24, 30, 36, 42, 47):
    d.line((9, y, 34, y), fill=INK)
d.line((9, 24, 9, 52), fill=INK); d.line((34, 24, 34, 52), fill=INK)
d.rectangle((24, 31, 30, 35), fill=(232, 200, 120))      # the Library's deck marked
d.rectangle((6, 64, 38, 66), fill=INK)
for y in (70, 74, 78, 82):
    d.line((6, y, 30 + (y % 8), y), fill=(150, 150, 170))
# Middle panel: deck 6's plan, the Library a block.
d.rectangle((47, 12, 81, 80), outline=INK)
for y in (24, 40, 56, 68):
    d.line((47, y, 81, y), fill=INK)
d.line((64, 12, 64, 80), fill=INK)
d.rectangle((65, 41, 80, 55), fill=(232, 200, 120))
for y in (16, 20):
    d.line((49, y, 62, y), fill=(150, 150, 170))
# Right panel: the bookcase from the game, framed.
lib = Image.open(LIB).convert("RGBA").crop((228, 98, 292, 163))
fx, fy = 90, 14
d.rectangle((fx - 2, fy - 2, fx + 34 + 1, fy + 64 + 1), fill=(90, 70, 60))
im.alpha_composite(lib.crop((26, 0, 60, 64)), (fx, fy))
# The odd book (lib 267, 115) in the crop: (267 - 228 - 26, 115 - 98) = (13, 17): circled.
bx, by = fx + 13, fy + 17
d.ellipse((bx - 7, by - 9, bx + 7, by + 9), outline=RED, width=1)
d.ellipse((bx - 8, by - 8, bx + 8, by + 10), outline=RED, width=1)
im.save(HERE / "rough.png")
im.resize((W * 4, H * 4), Image.NEAREST).save(HERE / "rough-x4.png")
print(HERE / "rough-x4.png")
