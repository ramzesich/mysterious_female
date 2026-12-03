"""The Internet Cafe's printer desk (2026-12-03, the user: "This printer needs to be smaller, and sit on an office desk
table"): the cafe's own desk (`cafe-desk/frame_0.png`) with its monitor and keyboard (rows 0 to 19) and its PC tower
(columns 23 to 34 under the top) taken out by rule; the crossbar run through where the tower stood, in its own pixels.

    python assets/source/ship/cafe-desk-bare/make.py
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
src = Image.open(HERE.parent / "cafe-desk" / "frame_0.png").convert("RGBA")
p = src.copy()
for y in range(0, 20):
    for x in range(p.width):
        p.putpixel((x, y), (0, 0, 0, 0))
for y in range(24, 48):
    for x in range(23, 35):
        p.putpixel((x, y), src.getpixel((18, y)) if y in (41, 42) else (0, 0, 0, 0))
p.save(HERE / "frame_0.png")
print("ok", p.getbbox())
