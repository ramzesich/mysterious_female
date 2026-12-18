"""The scenery flats (deck 7's play-test, 8, 2026-12-09): each try cut to its frame, and its canvas made whole: the generator took
the painting's white clouds and pale sky for background (holes the wall showed through); every hole inside the frame is filled
with a soft white, the clouds' own; the two the user chose (palm 1, sunset 2: "These look fine to me") washed 20% toward the
corridor's wall as the props round them, into assets/source/things/flat-palm.png and flat-sun.png (in their own colours:
OWN_COLOURS in tools/build_things.py). python mend.py -> <name>-whole.png, then tools/build_things.py
Since 2026-12-18 they stand on the flight's steps (the stairs' blockers, 7), which give 11 px each: both 22 px wide, whole
columns left out (`OUT`: four of the palm's where its neighbours are most alike, the sunset's plain sky and sea either side of
the sun), no pixel changed."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
WHITE = (240, 245, 247, 255)
CHOSEN = {"palm-1": "flat-palm", "sun-2": "flat-sun"}
OUT = {"palm-1": {14, 16, 18, 21}, "sun-2": {*range(5, 11), *range(23, 29)}}        # (26 to 22, 34 to 22)
WALL, WASH = np.array((0xe9, 0xdf, 0xcc)), 0.2
for n in ("palm-1", "palm-2", "sun-1", "sun-2"):
    im = Image.open(HERE / f"{n}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    for y in range(1, im.height - 1):
        for x in range(1, im.width - 1):
            if im.getpixel((x, y))[3] < 128:
                im.putpixel((x, y), WHITE)
    im.save(HERE / f"{n}-whole.png")
    if n in CHOSEN:
        a = np.array(im).astype(float)[:, [x for x in range(im.width) if x not in OUT[n]]]
        a[..., :3] = np.round(a[..., :3] + (WALL - a[..., :3]) * WASH)
        Image.fromarray(a.astype("uint8")).save(HERE.parents[1] / f"{CHOSEN[n]}.png")
