"""The stethoscope (the user, 2026-12-07: "Fix the stethoscope"), px by px from the inpainted try s1: its tube over the hooks'
rail, the two ear tubes hanging on one side, the round chest piece on the other. And the last specks cleaned. Into room-base.png: ../D.png, zoom.png."""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
X0, Y0 = 368, 50
ART = """
......KKKK....
....KKBBBBKK..
....KB....BK..
...KB......BK.
...KB......BK.
...KB......BK.
...KB......BK.
...KB......BK.
...KB......BK.
...KK......BK.
..KKKK.....BK.
.SL..LS....BK.
SL....LS...BK.
SL....LS...BK.
SL....LS...BK.
SL....LS...BK.
.SL..LS....BK.
.SL..LS....BK.
..TT.TT....BK.
..TT.TT....BK.
...........BK.
.........SSSS.
........SWWLLS
........SWLLDS
........SLLDDS
.........SSSS.
"""
C = {"K": "#2e2a3a", "B": "#4d5f86", "S": "#5f6b78", "L": "#aab6c0", "W": "#f4f8fa", "D": "#8794a0", "T": "#221c26"}
im = Image.open(H / "room-base.png").convert("RGB")
for y, row in enumerate(ART.strip("\n").split("\n")):
    for x, c in enumerate(row):
        if c != ".":
            h = C[c]
            im.putpixel((X0 + x, Y0 + y), tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)))
# The first redraw's darker teak left round the couch, the rod and the scale: the panelling's own colour.
for y in range(90, 121):
    for x in range(100, 206):
        r, g, b = im.getpixel((x, y))
        if r < 182 and g < 140 and b < 112 and r - b > 32 and x % 24:
            im.putpixel((x, y), (199, 161, 129))
# The handrail's bracket behind the desk's bell taken out (the user: "What is this grey smear?"): the wall beside it.
for y in range(86, 95):
    for x in (286, 287):
        im.putpixel((x, y), im.getpixel((283, y)))
# The small tray on the counter out: the strip of tablets stands on the counter itself (the user, 2026-12-07).
for y, c in ((88, (214, 218, 220)), (89, (199, 161, 129)), (90, (199, 161, 129))):
    for x in range(32, 49):
        im.putpixel((x, y), c)
# The porthole 14 px lower: the game's horizon is 58 px over her floor, and over it the glass showed only sky.
hole = im.crop((109, 42, 136, 67))
wall = im.crop((109, 12, 136, 37))
im.paste(wall, (109, 42))
im.paste(hole, (109, 42 + 14))
# The scale's edges mended: its platform's forward end as its aft one, the old teak at its column's foot, a speck by its dial.
for y, c in ((124, (106, 112, 122)), (125, (95, 99, 120)), (126, (102, 92, 110)), (127, (95, 99, 120))):
    im.putpixel((171, y), c)
im.putpixel((172, 126), (188, 210, 220))
for x in (173, 177):
    im.putpixel((x, 120), (65, 76, 96))
for x, y in ((180, 82), (181, 82), (179, 82), (180, 81)):
    if im.getpixel((x, y))[1] < 200:
        im.putpixel((x, y), (233, 231, 228))
im.save(H.parent / "D.png")
im.crop((300, 30, 384, 144)).resize((840, 1140), 0).save(H / "zoom.png")
