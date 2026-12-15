"""The book turned into a tablet (the user, 2026-12-15: a book on the table "might imply that it can be collected by the player"): the approved still
11CS kept px for px, only what is in front of her chest taken from the edits gen/sit-7..9.png -> still/tablet-N.png."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
BOX = (56, 28, 76, 47)
for n in (7, 8, 9):
    im = Image.open(HERE / "still/sitting.png").convert("RGBA")
    im.paste(Image.open(HERE / f"still/sit-{n}.png").convert("RGBA").crop(BOX), BOX[:2])
    im.save(HERE / f"still/tablet-{n}.png")

# The pale screens were lost against the sea: two with a dark casing, set px by px.
P = {"o": (30, 26, 38), "b": (52, 57, 72), "l": (84, 92, 112), "s": (215, 247, 249), "S": (178, 232, 240), "h": (233, 179, 141), "d": (193, 135, 104), "k": (92, 55, 35)}
# tablet-A: 11CX's own slant, its screen lit in a dark frame; tablet-B: its back seen at an angle, the lit screen along its near edge
A = """
32 .........ooo.
33 ........oblbo
34 .......oSsblo
35 .......osSblo
36 ......oSsblo.
37 ......ossblo.
38 .....oSsblo..
39 .....ossblo..
40 ....oSsblo...
41 ....osSblo...
42 ....okhbo....
43 .....hho.....
"""
B = """
32 .......oooo..
33 ......oSlllo.
34 .....oSsbbblo
35 .....osbbbblo
36 ....oSsbbbblo
37 ....osbbbblo.
38 ...oSsbbbblo.
39 ...osbbbblo..
40 ..oSsbbbblo..
41 ..osbbbblo...
42 ...okhbblo...
43 ....khhoo....
"""
for name, rows in (("A", A), ("B", B)):
    im = Image.open(HERE / "still/sitting.png").convert("RGBA")
    for y in range(32, 44):
        for x in range(57, 72):
            im.putpixel((x, y), (0, 0, 0, 0))
    for row in rows.strip().splitlines():
        y, line = row.split()
        for i, c in enumerate(line):
            if c != ".":
                im.putpixel((57 + i, int(y)), (*P[c], 255))
    im.save(HERE / f"still/tablet-{name}.png")
