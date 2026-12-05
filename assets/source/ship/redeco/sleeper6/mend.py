"""His cabin, approved (2026-12-03): seed 5 with seed 6's mattress pasted by its rim (x 37 to 96, rows 102 to 116); and
(2026-12-05, the user: "There's still that same leftover ... on the middle-bottom part of the bed when he is laying down
there") seed 5's glassy mattress top left over above that rim, row 101 x 38 to 96, filled with the wall's row over it.
    python mend.py  ->  sleeper6-s5m.png"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
a = Image.open(HERE / "sleeper6-s5.png").convert("RGBA")
b = Image.open(HERE / "sleeper6-s6.png").convert("RGBA")
a.paste(b.crop((37, 102, 97, 117)), (37, 102))
for x in range(38, 97):
    a.putpixel((x, 101), a.getpixel((x, 100)))
a.save(HERE / "sleeper6-s5m.png")
