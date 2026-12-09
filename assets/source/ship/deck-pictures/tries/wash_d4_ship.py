"""Deck 4's picture in the climb shelf's old place (the user, 2026-12-09: "let's replace the shelf on deck 4 with a nice picture.
The pillows can stay there"; JF of four tries): d4-ship-gold cut to its frame, washed 35% as the cabin corridors' pictures, into
assets/source/things/picture-d4-ship.png (its own colours: OWN_COLOURS in tools/build_things.py). python wash_d4_ship.py"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "d4-ship-gold.png").convert("RGBA")
im = im.crop(im.getbbox())
a = np.array(im).astype(float)
a[..., :3] = np.round(a[..., :3] + (np.array((0xe9, 0xdf, 0xcc)) - a[..., :3]) * 0.35)
Image.fromarray(a.astype("uint8")).save(HERE.parents[2] / "things" / "picture-d4-ship.png")
