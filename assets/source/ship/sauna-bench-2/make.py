"""The sauna's bench from the user's choice of three (2026-12-15: 11DT, tries/2.png), off the green, its near blacks the ship's ink: frame_0.png. Run tools/build_ship_art.py after.
The tries: `edit_image_pro_flash` of rough.png, 5 generations each: 11DS ab724a22-b0d5-4854-9a1d-6faa293580ba, 11DT b57964f9-c3fd-42e2-a8f3-eaeff286bc80,
11DU b77e98d0-6e5e-4eb2-8b39-906a5dae3bcf. Set in the sauna with the massage's guest sat on it: docs/part-11-round-3/deck11/bench_place.py."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "tries/2.png").convert("RGBA"); px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, _ = px[x, y]
        if g - r > 45 and g - b > 40:
            px[x, y] = (0, 0, 0, 0)
        elif r + g + b < 127 and max(r, g, b) < 58:
            px[x, y] = (46, 34, 47, 255)
        elif g >= r - 4:                      # (the ground's tint on the boards' edges: their outline)
            px[x, y] = (82, 54, 40, 255)
im.save(HERE / "frame_0.png"); print(im.getbbox())
