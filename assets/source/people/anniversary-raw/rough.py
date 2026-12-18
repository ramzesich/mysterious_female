"""Le Bistro's anniversary couple (deck 12; the user, 2026-12-18: "2" of three ideas, "1" of three looks): the rough PixelLab redraws.
Their own table and chairs as the game has them (px 163 of the room is this picture's left edge, the floor its row 84), two seated
people of the cast at the size of grown-ups beside her, their hands across the cloth. On green, 88 x 88: rough.png"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parents[3]; sys.path.insert(0, str(R / "tools"))
from PIL import Image, ImageDraw, ImageOps
from build_restaurants import place
GREEN, LEFT, FLOOR = (0, 200, 60, 255), 163, 84
P = R / "assets/source/people"


def seat(im, x, flip=False):
    """Chair and table boxes are 66 x 40, the floor their foot."""
    return (ImageOps.mirror(im) if flip else im), (x - LEFT, FLOOR - 40)


def person(name, k=0.87):
    im = Image.open(P / name / "stand.png").convert("RGBA"); im = im.crop(im.getbbox())
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.putalpha(im.getchannel("A").point(lambda v: 255 if v > 120 else 0)); return im


def rough():
    chair, table = place(0)
    c = Image.new("RGBA", (88, 88), GREEN); d = ImageDraw.Draw(c)
    for im, at in (seat(chair, 172 - 3), seat(chair, 240 - 62, True)): c.alpha_composite(im, (max(0, at[0]), at[1])) if at[0] >= 0 else None
    her, him = person("cagneys_pearl"), ImageOps.mirror(person("cagneys_tweed"))
    c.alpha_composite(her, (12, FLOOR - her.height)), c.alpha_composite(him, (76 - him.width, FLOOR - him.height))
    # (The dress and the suit in their colours, the legs going under the cloth; the arms across the table, the hands together.)
    c.alpha_composite(table, (206 - 33 - LEFT, FLOOR - 40))
    for x0, x1, col in ((25, 42, (214, 160, 130, 255)), (46, 62, (30, 30, 38, 255))): d.line((x0, 62, x1, 59), fill=col, width=3)
    d.rectangle((40, 56, 47, 60), fill=(226, 172, 142, 255))
    return c


if __name__ == "__main__":
    im = rough(); im.save(HERE / "rough.png"); im.resize((880, 880), 0).save(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "look.png")
