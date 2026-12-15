"""The chosen still, 11CS (still/sit-5.png), with the last of the furniture's pixels taken off her: still/sitting.png."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "still/sit-5.png").convert("RGBA")
px = im.load()
WOOD = {(0xab, 0x94, 0x72), (0xcb, 0xb5, 0x94)}
for y in range(80):
    for x in range(112):
        table = 47 <= y <= 51 and x >= 58
        foot = y >= 68 and x >= 68
        if px[x, y][3] and ((px[x, y][:3] in WOOD and (table or foot)) or (y == 54 and px[x, y][:3] == (0x69, 0x54, 0x3f)) or (y == 69 and x < 60)):
            px[x, y] = (0, 0, 0, 0)
px[66, 69] = (0x5C, 0x37, 0x23, 255)   # (a hole in her shoe, where the table's foot had its colour)
im.save(HERE / "still/sitting.png")
