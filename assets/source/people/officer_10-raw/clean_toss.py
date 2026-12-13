"""The toss (`tries/toss-2`) cleaned into `toss/`: his far hand, hanging, showed as a dark lump behind his hip in frames 4 to 13 (the
same fault the user had taken out of his stand); cleared outside the line of his back as `tries/off.png` has it. And the cap's
gold left on his bald head for one frame (13)."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
BACK = {77: 43, 78: 44, 79: 44, 80: 44, **{y: 44 for y in range(81, 90)}}      # row: the first column that is his
(HERE / "toss").mkdir(exist_ok=True)
for i in range(17):
    im = Image.open(HERE / f"tries/toss-2/{i}.png").convert("RGBA")
    if 4 <= i <= 13:
        for y, x0 in BACK.items():
            for x in range(30, x0):
                im.putpixel((x, y), (0, 0, 0, 0))
    if i == 13:
        for x in (45, 46):
            im.putpixel((x, 52), (0xA5, 0x6B, 0x4D, 255))
    # (The same hand in front of his belly as the cap leaves it: 2 and 3.)
    for x, y in {2: [(x, y) for y in (73, 74) for x in (55, 56, 57)], 3: [(x, y) for y in range(74, 79) for x in (55, 56)]}.get(i, []):
        im.putpixel((x, y), (0, 0, 0, 0))
    im.save(HERE / f"toss/{i}.png")
