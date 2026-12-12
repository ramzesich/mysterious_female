"""The golf ball, drawn by rule as a round disc (a dark outline stepped as a circle, white, a grey shade at its lower
right, a lit pixel at its upper left), a little bigger than life as the cup is: ball.png (7 px; ball-8.png the 8 px
try). The 6 px square-cornered one was "not round" (the user, 2026-12-12).

    python assets/source/people/golfer-raw/ball.py"""
from pathlib import Path
from PIL import Image
K, W, G, L = (38, 34, 52, 255), (240, 240, 236, 255), (168, 170, 184, 255), (255, 255, 255, 255)
BALLS = {
    "ball.png": ["..KKK..",
                 ".KLWWK.",
                 "KLWWWWK",
                 "KWWWWGK",
                 "KWWWGGK",
                 ".KWGGK.",
                 "..KKK.."],
}
for name, rows in BALLS.items():
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                im.putpixel((x, y), {"K": K, "W": W, "G": G, "L": L}[ch])
    im.save(Path(__file__).resolve().parent / name)
