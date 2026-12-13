"""The user's own pixels in her push (2026-12-13): frames 4 and 5 as she is drawn pushing the steward's trolley, edited in Paint at 1x, magenta
empty. `frame-<k>-by-hand.png` are the user's, never written by a tool; `frame-<k>-given.png` what they were given. Only what differs between
the two goes into the source frames (`3.png`, `4.png`, facing the other way). Run after `clean.py` and `mend_hair.py`; again, it changes nothing."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
EMPTY = (255, 0, 255)
for k in (4, 5):
    given, hand = (Image.open(HERE / f"frame-{k}-{w}.png").convert("RGB") for w in ("given", "by-hand"))
    src = HERE / f"{k - 1}.png"; im = Image.open(src).convert("RGBA"); n = 0
    for y in range(84):
        for x in range(84):
            q = hand.getpixel((x, y))
            if q != given.getpixel((x, y)):
                im.putpixel((83 - x, y), (0, 0, 0, 0) if q == EMPTY else q + (255,)); n += 1
    im.save(src); print(k, n, "px")
