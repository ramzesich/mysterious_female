"""The chosen try, CY (the user, 2026-12-06), cleaned: the two small hooks the generator hung under its ends (a line
down columns 16 and 143 from row 17 to 25, a ring at its foot) taken out. tries/cy-striped.png -> cy.png.

    python assets/source/things/hammock/clean.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "tries" / "cy-striped.png").convert("RGBA")
px = im.load()
for x0 in (15, 142):          # the hooks' three columns; the rods run clear of them on these rows
    for y in range(17, 26):
        for x in range(x0, x0 + 3):
            px[x, y] = (0, 0, 0, 0)
im.save(HERE / "cy.png")
print("ok")
